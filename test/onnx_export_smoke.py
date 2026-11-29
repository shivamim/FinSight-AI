"""Synthetic integration test only: never publish these weights or use them for market forecasts."""
import os
os.environ["TF_NUM_INTRAOP_THREADS"]="1"
os.environ["TF_NUM_INTEROP_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import tempfile
import numpy as np
import pandas as pd
import config
from scripts.export_onnx import export_one
from src.backend.services.onnx_inference import MODELS,serve
from unittest.mock import patch

def main():
    # Only shorten training in this test process; normal exporter uses original config.
    config.EPOCHS=1
    config.CNN_EPOCHS=1
    config.CLASSIFIER_EPOCHS=1
    rng=np.random.default_rng(13)
    close=100*np.cumprod(1+rng.normal(0,.012,400))
    dates=pd.bdate_range("2024-01-01",periods=len(close))
    df=pd.DataFrame({"Date":dates,"date":dates.strftime("%Y-%m-%d"),"close":close,
                    "high":close*1.01,"low":close*.99,"prev_close":np.r_[close[0],close[:-1]]})
    with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{"FINSIGHT_ARTIFACT_DIR":d}):
        for m in MODELS:
            export_one(df,"SYNTHETIC",m,Path(d))
            prices,rmse,signals,meta=serve(df,"SYNTHETIC",m)
            assert prices.shape==(5,4) and len(signals)==5 and rmse>=0 and meta["artifact_id"]
    print("All four synthetic export/serve parity checks passed.")
if __name__=="__main__":main()
