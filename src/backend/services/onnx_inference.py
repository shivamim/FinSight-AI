"""TensorFlow-free serving for offline-validated per-symbol ONNX bundles."""
import os
import re
import io
import json
import hashlib
import zipfile
from pathlib import Path
from datetime import date, timedelta
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from types import SimpleNamespace

import numpy as np
import pandas as pd
import config
from src.backend.services.indicator_features import _build_features

MODELS=("lstm","bilstm","gru","cnn_lstm")
MAX_BYTES=20*1024*1024
SCHEMA=1

def inference_only():
    return os.getenv("FINSIGHT_INFERENCE_ONLY","").lower() in ("1","true","yes") or bool(os.getenv("RENDER"))

def symbol_key(symbol,algorithm):
    if not re.fullmatch(r"[A-Z0-9&._-]{1,40}",symbol) or algorithm not in MODELS or symbol in (".",".."):
        raise ValueError("Invalid model artifact identifier.")
    return f"{symbol}/{algorithm}.zip"

def storage_config():
    base=os.getenv("MODEL_STORAGE_URL","").rstrip("/")
    key=os.getenv("MODEL_STORAGE_KEY","").strip()
    bucket=os.getenv("MODEL_STORAGE_BUCKET","finsight-models")
    if base:
        u=urlsplit(base)
        if u.scheme!="https" or not u.hostname or u.path or u.query or u.fragment or u.username or u.password:
            raise ValueError("MODEL_STORAGE_URL must be the HTTPS Supabase project origin.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",bucket):
        raise ValueError("Invalid model storage bucket.")
    return base,key,bucket

def load_blob(symbol,algorithm):
    name=symbol_key(symbol,algorithm)
    local=Path(os.getenv("FINSIGHT_ARTIFACT_DIR","onnx_artifacts"))/name
    if local.is_file():
        if local.stat().st_size>MAX_BYTES:
            raise ValueError("Model bundle exceeds allowed size.")
        return local.read_bytes()
    base,key,bucket=storage_config()
    if not base or not key:
        raise ValueError(f"No offline model for {symbol} / {algorithm}. Export and upload it first.")
    url=base+"/storage/v1/object/authenticated/"+quote(bucket,safe="")+"/"+quote(name,safe="/")
    try:
        with urlopen(Request(url,headers={"Authorization":"Bearer "+key,"apikey":key}),timeout=25) as resp:
            data=resp.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES:
            raise ValueError("Model bundle exceeds allowed size.")
        return data
    except HTTPError as exc:
        if exc.code in (400,404):
            raise ValueError(f"No offline model for {symbol} / {algorithm}. Export and upload it first.") from None
        raise RuntimeError("Private model storage access failed. Check backend configuration.") from None
    except (OSError,TimeoutError):
        raise RuntimeError("Model storage unavailable. Try again later.") from None

def unpack(blob,symbol,algorithm):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names=z.namelist()
        expected={"meta.json","regressor.onnx","classifier.onnx"}
        if set(names)!=expected or len(names)!=3 or sum(x.file_size for x in z.infolist())>MAX_BYTES:
            raise ValueError("Unexpected or oversized model bundle.")
        meta=json.loads(z.read("meta.json"))
        if meta.get("schema")!=SCHEMA or meta.get("symbol")!=symbol or meta.get("algorithm")!=algorithm or meta.get("parity_verified") is not True:
            raise ValueError("Incompatible or unvalidated offline model bundle.")
        graphs={n:z.read(n) for n in ("regressor.onnx","classifier.onnx")}
        for n,b in graphs.items():
            if hashlib.sha256(b).hexdigest()!=meta["sha256"][n]:
                raise ValueError("Model artifact checksum mismatch.")
    return meta,graphs

def clean_prices(df,cols):
    raw=df[cols].copy()
    for col in cols:
        raw[col]=pd.to_numeric(raw[col].astype(str).str.replace(",","",regex=False),errors="coerce")
    return raw.replace([np.inf,-np.inf],np.nan).dropna().reset_index(drop=True)

class AffineScaler:
    def __init__(self,meta):
        self.scale=np.asarray(meta["scale"],dtype=np.float64)
        self.offset=np.asarray(meta["offset"],dtype=np.float64)
        if self.scale.ndim!=1 or self.scale.shape!=self.offset.shape or not np.isfinite(self.scale).all() or not np.isfinite(self.offset).all() or (self.scale<=0).any():
            raise ValueError("Invalid scaler metadata.")
    def transform(self,x):
        x=np.asarray(x)
        return x*self.scale.astype(x.dtype)+self.offset.astype(x.dtype)
    def inverse(self,x):
        return (x-self.offset)/self.scale

def run_session(graph,shape):
    import onnxruntime as ort
    options=ort.SessionOptions()
    options.intra_op_num_threads=1
    options.inter_op_num_threads=1
    options.enable_cpu_mem_arena=False
    options.enable_mem_pattern=False
    session=ort.InferenceSession(graph,sess_options=options,providers=["CPUExecutionProvider"])
    inputs=session.get_inputs()
    if len(inputs)!=1 or len(session.get_outputs())!=1 or list(inputs[0].shape[1:])!=list(shape):
        raise ValueError("Model input shape does not match metadata.")
    name=inputs[0].name
    def predict(x):
        out=session.run(None,{name:np.asarray(x,dtype=np.float32).reshape((1,*shape))})[0]
        if not np.isfinite(out).all():
            raise ValueError("Model returned non-finite output.")
        return out[0]
    return predict

def price_forecast(df,meta,predict):
    raw=clean_prices(df,["close","high","low","prev_close"])
    model=np.column_stack([raw.close,raw.high-raw.close,raw.close-raw.low,raw.prev_close])
    shape=tuple(meta["regressor"]["shape"])
    steps=int(np.prod(shape[:-1]))
    if shape[-1]!=4 or len(raw)<steps+1:
        raise ValueError("Insufficient or incompatible historical data.")
    scaler=AffineScaler(meta["regressor"])
    if len(scaler.scale)!=4:
        raise ValueError("Invalid regression scaler.")
    window=scaler.transform(model[-steps:].astype(np.float64))
    results=[]
    prev=float(raw.close.iloc[-1])
    for _ in range(config.FORECAST_DAYS):
        y=np.asarray(predict(window),dtype=np.float64)
        if y.shape!=(4,):
            raise ValueError("Invalid regression output.")
        close,hs,ls,_=scaler.inverse(y)
        hs,ls=abs(hs),abs(ls)
        if not np.isfinite([close,hs,ls]).all() or close<=0 or close-ls<=0:
            raise ValueError("Model produced an invalid price path. Refresh offline weights.")
        results.append([close+hs,close-ls,close,prev])
        window=np.vstack((window[1:],scaler.transform(np.array([[close,hs,ls,prev]]))[0]))
        prev=close
    return np.array(results)

def classifier_forecast(df,prices,meta,predict):
    raw=clean_prices(df,["close","high","low"])
    feat=_build_features(raw)
    cfg=meta["classifier"]
    shape=tuple(cfg["shape"])
    steps,nfeat=shape
    if list(feat.columns)!=cfg["features"] or nfeat!=len(feat.columns) or len(feat)<=steps:
        raise ValueError("Classifier feature mismatch or insufficient history.")
    scaler=AffineScaler(cfg)
    window=scaler.transform(feat.values.astype(np.float32)[:-1])[-steps:].copy()
    signals=[]
    for high,low,close,_ in prices:
        p=np.asarray(predict(window))
        if p.shape!=(3,) or not np.isfinite(p).all() or (p<0).any() or not np.isclose(p.sum(),1,atol=1e-4):
            raise ValueError("Invalid classifier output.")
        idx=int(np.argmax(p))
        signals.append({"label":config.SIGNAL_LABELS[idx],"signal":idx,"confidence":round(float(p[idx])*100,1),
                        "probs":{config.SIGNAL_LABELS[i]:round(float(p[i])*100,1) for i in range(3)},
                        "color":config.SIGNAL_COLORS[idx],"marker":config.SIGNAL_MARKERS[idx]})
        raw=pd.concat([raw,pd.DataFrame({"close":[close],"high":[high],"low":[low]})],ignore_index=True)
        feat=_build_features(raw)
        if not feat.empty:
            nxt=scaler.transform(feat[cfg["features"]].iloc[-1].values.astype(np.float32).reshape(1,-1))[0]
            window=np.vstack((window[1:],nxt))
    return signals

def serve(df,symbol,algorithm,with_signals=True):
    meta,graphs=unpack(load_blob(symbol,algorithm),symbol,algorithm)
    origin=pd.to_datetime(df["Date"]).max().date()
    trained=date.fromisoformat(meta["training_data_end"])
    if trained>origin:
        raise ValueError("Artifact training data is newer than market history. Refusing look-ahead.")
    if origin-trained>timedelta(days=int(os.getenv("MODEL_MAX_AGE_DAYS","30"))):
        raise ValueError(f"Offline weights for {symbol} / {algorithm} are stale. Refresh the exported model.")
    regression=run_session(graphs.pop("regressor.onnx"),meta["regressor"]["shape"])
    prices=price_forecast(df,meta,regression)
    del regression
    signals=None
    if with_signals:
        classifier=run_session(graphs.pop("classifier.onnx"),meta["classifier"]["shape"])
        signals=classifier_forecast(df,prices,meta,classifier)
        del classifier
    score=float(meta["rmse"])
    if not np.isfinite(score) or score<0:
        raise ValueError("Invalid offline benchmark.")
    return prices,score,signals,{"trained_at":meta["trained_at"],"training_data_end":meta["training_data_end"],"artifact_id":meta["artifact_id"],"n_rows":meta["n_rows"],"rmse_scope":"offline training snapshot, full scaled sequence"}
