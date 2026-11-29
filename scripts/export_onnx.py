"""Train the original models offline and publish only parity-verified ONNX artifacts.

Run in a separate Python 3.11 environment; never run on Render.
"""
import argparse
import hashlib
import json
import os
import sys
import zipfile
from pathlib import Path
from datetime import datetime, timezone
from importlib import import_module
from unittest.mock import patch

os.environ.setdefault("CUDA_VISIBLE_DEVICES","-1")
os.environ.setdefault("MPLBACKEND","Agg")
os.environ.setdefault("TF_NUM_INTRAOP_THREADS","2")
os.environ.setdefault("TF_NUM_INTEROP_THREADS","2")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import tensorflow as tf
import tf2onnx
import onnx
from utils import model_registry
from src.backend.services.nse_service import fetch_data
from src.backend.services.onnx_inference import (MODELS,SCHEMA,MAX_BYTES,symbol_key,run_session,
    price_forecast,classifier_forecast,clean_prices,_build_features)

def convert(model):
    shape=tuple(int(n) for n in model.input_shape[1:])
    spec=(tf.TensorSpec((1,*shape),tf.float32,name="input"),)
    @tf.function(input_signature=spec)
    def forward(x):
        return model(x,training=False)
    graph,_=tf2onnx.convert.from_function(forward,input_signature=spec,opset=17)
    onnx.checker.check_model(graph)
    data=graph.SerializeToString()
    return data,shape

def scaler_meta(scaler,shape):
    return {"shape":list(shape),"scale":scaler.scale_.tolist(),"offset":scaler.min_.tolist()}

def export_one(df,symbol,algo,destination):
    # Capture the actual classifier + fitted scaler at its existing save hook.
    # No pickle, no untrusted artifacts, and no alteration of training logic.
    captured={}
    def capture(sym,name,model,scaler,sig,metrics=None):
        captured[name]=(model,scaler,sig)
    reg=import_module("models."+algo)
    clf=import_module("models.classifiers."+algo)
    tf.keras.backend.clear_session()
    with patch.object(model_registry,"save",side_effect=capture):
        original,rmse,wrapper=getattr(reg,algo)(df,symbol=symbol,force_retrain=True,return_model=True)
        original_signals=getattr(clf,algo+"_classifier")(df,original,symbol=symbol,force_retrain=True)
    classifier,scaler,sig=next(v for k,v in captured.items() if k.endswith("-CLF"))
    reg_bytes,reg_shape=convert(wrapper.model)
    clf_bytes,clf_shape=convert(classifier)
    rmse=float(rmse["close"] if isinstance(rmse,dict) else rmse)
    meta={"schema":SCHEMA,"symbol":symbol,"algorithm":algo,"trained_at":datetime.now(timezone.utc).isoformat(),
          "training_data_end":pd.to_datetime(df["Date"]).max().date().isoformat(),"n_rows":len(df),
          "rmse":rmse,"regressor":scaler_meta(wrapper.scaler,reg_shape),
          "classifier":{**scaler_meta(scaler,clf_shape),"features":sig["feat_columns"]}}
    # Exact feature order and values must match the original classifier.
    raw=clean_prices(df,["close","high","low"])
    pd.testing.assert_frame_equal(clf._build_features(raw),_build_features(raw),check_exact=False,rtol=1e-8,atol=1e-8)
    # Check both graph outputs and the entire recursive five-day forecast.
    for model,graph,shape in ((wrapper.model,reg_bytes,reg_shape),(classifier,clf_bytes,clf_shape)):
        predict=run_session(graph,shape)
        for seed in range(3):
            x=np.random.default_rng(seed).uniform(0,1,shape).astype(np.float32)
            expected=model(x.reshape((1,*shape)),training=False).numpy()[0]
            np.testing.assert_allclose(predict(x),expected,rtol=1e-4,atol=1e-5)
        del predict
    pred=price_forecast(df,meta,run_session(reg_bytes,reg_shape))
    np.testing.assert_allclose(pred,original,rtol=1e-4,atol=.02)
    signals=classifier_forecast(df,pred,meta,run_session(clf_bytes,clf_shape))
    for a,b in zip(original_signals,signals):
        if a["label"]!=b["label"] or any(abs(a["probs"][k]-b["probs"][k])>.2 for k in a["probs"]):
            raise RuntimeError("Rolling classifier parity failed; artifact not published.")
    meta["parity_verified"]=True
    meta["sha256"]={"regressor.onnx":hashlib.sha256(reg_bytes).hexdigest(),"classifier.onnx":hashlib.sha256(clf_bytes).hexdigest()}
    meta["artifact_id"]=hashlib.sha256((meta["sha256"]["regressor.onnx"]+meta["sha256"]["classifier.onnx"]).encode()).hexdigest()[:20]
    path=destination/symbol_key(symbol,algo)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    with zipfile.ZipFile(tmp,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("meta.json",json.dumps(meta,allow_nan=False))
        z.writestr("regressor.onnx",reg_bytes)
        z.writestr("classifier.onnx",clf_bytes)
    if tmp.stat().st_size>MAX_BYTES or len(reg_bytes)+len(clf_bytes)>MAX_BYTES-100000:
        tmp.unlink()
        raise ValueError("Bundle too large.")
    tmp.replace(path)
    print("VERIFIED:",path,"artifact:",meta["artifact_id"],flush=True)
    tf.keras.backend.clear_session()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--symbols",nargs="+",required=True)
    p.add_argument("--algorithms",nargs="+",choices=MODELS,default=list(MODELS))
    p.add_argument("--output",type=Path,default=Path("onnx_artifacts"))
    args=p.parse_args()
    for symbol in args.symbols:
        symbol=symbol.upper()
        symbol_key(symbol,args.algorithms[0])
        df,_,_=fetch_data(symbol)
        for algo in args.algorithms:
            export_one(df,symbol,algo,args.output)

if __name__=="__main__":
    main()
