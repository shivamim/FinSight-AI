import os
import secrets
import threading
from datetime import date, timedelta
from fastapi import APIRouter, HTTPException, Header, Query
from src.backend.services.cortex import store, today

router=APIRouter()
_refresh_lock=threading.Lock()

def authorize(token):
    expected=os.getenv("RESEARCH_ACCESS_TOKEN","").strip()
    if os.getenv("RENDER") and not expected:
        raise HTTPException(503,"Set RESEARCH_ACCESS_TOKEN to enable Cortex on Render.")
    if expected and not secrets.compare_digest(expected.encode(),(token or "").encode()):
        raise HTTPException(401,"Research access token required.")

@router.get("/cortex/status")
def status():
    return {"requires_token":bool(os.getenv("RESEARCH_ACCESS_TOKEN","").strip()),
            "enabled":not os.getenv("RENDER") or bool(os.getenv("RESEARCH_ACCESS_TOKEN","").strip()),
            "storage":store().storage}

@router.get("/cortex/overview")
def overview(symbol:str|None=None,regime:str|None=None,horizon:int=Query(5,ge=1,le=5),x_research_token:str|None=Header(None)):
    authorize(x_research_token)
    if regime and regime not in ("BULL","BEAR","SIDEWAYS","UNKNOWN"):
        raise HTTPException(400,"Invalid market regime.")
    try:
        s=store()
        return {**s.overview(symbol.upper().strip() if symbol else None,regime,horizon),"symbols":s.symbols()}
    except Exception:
        raise HTTPException(503,"Cortex storage unavailable. Check database configuration.") from None

@router.post("/cortex/refresh/{symbol}")
def refresh(symbol:str,x_research_token:str|None=Header(None)):
    authorize(x_research_token)
    if not _refresh_lock.acquire(blocking=False):
        raise HTTPException(429,"An outcome refresh is already running.")
    try:
        s=store()
        symbol=symbol.strip().upper()
        if symbol not in s.symbols():
            raise HTTPException(404,"No stored forecasts for this symbol.")
        targets=s.pending(symbol)
        if not targets:
            return {"settled":0,"message":"No past unresolved target dates."}
        # Read exact dated raw closes directly; do not invoke training or shared preprocessing globals.
        from nselib import capital_market
        import pandas as pd
        last=min(date.fromisoformat(max(targets)),date.fromisoformat(today())-timedelta(days=1))
        first=max(date.fromisoformat(min(targets)),last-timedelta(days=90))
        raw=capital_market.price_volume_and_deliverable_position_data(symbol=symbol,from_date=first.strftime("%d-%m-%Y"),to_date=last.strftime("%d-%m-%Y"))
        actuals={}
        if raw is not None and not raw.empty:
            for _,row in raw.iterrows():
                d=pd.to_datetime(row["Date"],dayfirst=True,errors="coerce")
                if pd.notna(d):
                    actuals[d.strftime("%Y-%m-%d")]=row["ClosePrice"]
        n=s.settle(symbol,actuals)
        return {"settled":n,"message":"Matched exact historical dates within the latest 90-day window. Older missing dates and non-trading dates may remain unresolved."}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503,"Outcome refresh unavailable. NSE data or storage could not be retrieved.") from None
    finally:
        _refresh_lock.release()
