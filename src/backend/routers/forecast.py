"""
routers/forecast.py
━━━━━━━━━━━━━━━━━━━
POST /api/forecast        — start a forecast job
GET  /api/jobs/{job_id}  — poll job status / result
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import re
from src.backend.services.job_manager import job_manager, QueueFull
from src.backend.services.nse_service import run_single_forecast, run_all_forecast

from src.backend.services.cortex import capture
from src.backend.services.onnx_inference import inference_only

router = APIRouter()


def tracked_forecast(job, func, *args):
    result = func(job, *args)
    result['cortex'] = capture(result, job.job_id)
    return result


class ForecastRequest(BaseModel):
    symbol:    str = Field(min_length=1,max_length=40)
    algorithm: str   # "lstm" | "bilstm" | "gru" | "cnn_lstm" | "all"
    force_retrain: bool = False   # ignore cached weights and train from scratch


@router.get("/forecast/mode")
def forecast_mode():
    return {"inference_only":inference_only()}


@router.post("/forecast")
def start_forecast(req: ForecastRequest):
    symbol    = req.symbol.upper().strip()
    algorithm = req.algorithm.lower().strip()

    if not re.fullmatch(r'[A-Z0-9&._-]{1,40}', symbol):
        raise HTTPException(400, 'Invalid stock symbol')

    valid = {"lstm", "bilstm", "gru", "cnn_lstm", "all"}
    if algorithm not in valid:
        raise HTTPException(status_code=400, detail=f"algorithm must be one of {valid}")

    if inference_only() and req.force_retrain:
        raise HTTPException(409, "Cloud training is disabled. Export updated models offline.")

    suffix = " (forced retrain)" if req.force_retrain else ""

    try:
        if algorithm == "all":
            job_id = job_manager.submit(
                tracked_forecast,
                run_all_forecast,
                symbol,
                req.force_retrain,
                description=f"All algorithms — {symbol}{suffix}",
            )
        else:
            job_id = job_manager.submit(
                tracked_forecast,
                run_single_forecast,
                symbol,
                algorithm,
                req.force_retrain,
                description=f"{algorithm.upper()} forecast — {symbol}{suffix}",
            )

    except QueueFull as exc:
        raise HTTPException(429, str(exc)) from None

    return {"job_id": job_id, "status": "pending"}


@router.get("/jobs/{job_id}")
def get_job(job_id: str):
    job = job_manager.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job_manager.to_dict(job)

