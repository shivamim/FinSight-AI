import os
import secrets
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field
from src.backend.services.job_manager import job_manager, JobStatus
from src.backend.services.agentic_research import DEFAULT_MODEL, run_research

router=APIRouter()
_lock=threading.Lock()
_executor=ThreadPoolExecutor(max_workers=1)
_jobs={}
TTL=1800
MAX_RECORDS=32

class ResearchRequest(BaseModel):
    forecast_job_id: str = Field(min_length=1,max_length=80)
    question: str = Field(default="",max_length=400)

def _configured():
    return bool(os.getenv("GROQ_API_KEY","").strip())
def _token():
    return os.getenv("RESEARCH_ACCESS_TOKEN","").strip()
def _authorize(access):
    if not _configured():
        raise HTTPException(503,"Groq research is not configured on the server.")
    token=_token()
    if os.getenv("RENDER") and not token:
        raise HTTPException(503,"Set RESEARCH_ACCESS_TOKEN before enabling cloud research.")
    if token and not secrets.compare_digest(token.encode(),(access or "").encode()):
        raise HTTPException(401,"Research access token required or invalid.")
def _prune():
    now=time.monotonic()
    for k,v in list(_jobs.items()):
        if v["status"] not in ("pending","running") and now-v["time"]>TTL:
            del _jobs[k]

@router.get("/research/status")
def status():
    return {"configured":_configured() and (not os.getenv("RENDER") or bool(_token())),
            "requires_token":bool(_token()),"model":os.getenv("GROQ_MODEL",DEFAULT_MODEL)}

@router.post("/research/jobs",status_code=202)
def start(req:ResearchRequest,x_research_token:str|None=Header(default=None)):
    _authorize(x_research_token)
    forecast=job_manager.get(req.forecast_job_id)
    if forecast is None:
        raise HTTPException(404,"Forecast job not found. Run a new forecast.")
    if forecast.status != JobStatus.DONE or not isinstance(forecast.result,dict):
        raise HTTPException(409,"Complete a forecast before starting research.")
    key=(req.forecast_job_id,req.question.strip())
    with _lock:
        _prune()
        for jid,v in _jobs.items():
            if v["key"]==key and v["status"] in ("pending","running","done") and (v["status"]!="done" or v["result"]["status"]=="complete"):
                return {"job_id":jid}
        if any(v["status"] in ("pending","running") for v in _jobs.values()):
            raise HTTPException(429,"A research job is already running. Try again after it completes.")
        if len(_jobs)>=MAX_RECORDS:
            del _jobs[min(_jobs,key=lambda k:_jobs[k]["time"])]
        jid=str(uuid.uuid4())
        _jobs[jid]={"key":key,"status":"pending","progress":"Queued","result":None,"error":None,"time":time.monotonic()}
    def update(message):
        with _lock:
            _jobs[jid]["progress"]=message
    def work():
        with _lock:
            _jobs[jid]["status"]="running"
        try:
            report=run_research(forecast.result,req.question,update)
            with _lock:
                _jobs[jid].update(status="done",progress="Research finished",result=report,time=time.monotonic())
        except Exception:
            with _lock:
                _jobs[jid].update(status="error",progress="Research failed",error="Research could not be completed. Check server configuration.",time=time.monotonic())
    _executor.submit(work)
    return {"job_id":jid}

@router.get("/research/jobs/{job_id}")
def poll(job_id:str,x_research_token:str|None=Header(default=None)):
    _authorize(x_research_token)
    with _lock:
        _prune()
        job=_jobs.get(job_id)
        if job is None:
            raise HTTPException(404,"Research job expired or not found.")
        return {"job_id":job_id,**{k:job[k] for k in ("status","progress","result","error")}}
