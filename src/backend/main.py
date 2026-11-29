"""
FinSight AI FastAPI Backend
Entry point — run with: uvicorn src.backend.main:app --reload --port 8000
"""
import sys
import os

# ── Add project root to sys.path so all existing modules are importable ──────
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from src.backend.services.access import access_state, allowed, RateWindow, bucket
from fastapi.middleware.cors import CORSMiddleware
from src.backend.routers import forecast, analysis, data, cache, research, cortex


app = FastAPI(
    title="FinSight AI API",
    description="Deep Learning Stock Forecasting API for NSE India",
    version="1.0.0",
)

_limits = RateWindow()

@app.middleware("http")
async def beta_access(request: Request, call_next):
    path = request.url.path.rstrip("/") or "/"
    if request.method == "OPTIONS" or path in ("/", "/health", "/api/access/status"):
        return await call_next(request)
    if not access_state()["configured"]:
        return JSONResponse({"detail":"Configure the backend beta access token."}, status_code=503)
    if not allowed(request.headers.get("X-Research-Token")):
        return JSONResponse({"detail":"Valid beta access token required."}, status_code=401)
    if access_state()["required"]:
        group, limit = bucket(request.method, path)
        if not _limits.allow(group, limit):
            return JSONResponse({"detail":"Request limit reached. Retry shortly."},status_code=429,headers={"Retry-After":"60"})
    return await call_next(request)

@app.get("/api/access/status")
def beta_status():
    return access_state()

@app.get("/api/access/check")
def beta_check():
    return {"ok":True}

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip().rstrip("/") for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(forecast.router, prefix="/api", tags=["Forecast"])
app.include_router(analysis.router, prefix="/api", tags=["Analysis"])
app.include_router(data.router,     prefix="/api", tags=["Data"])
app.include_router(cache.router,    prefix="/api", tags=["Model Cache"])
app.include_router(research.router, prefix="/api", tags=["Agentic Research"])
app.include_router(cortex.router, prefix="/api", tags=["Cortex"])


@app.get("/")
def root():
    return {"message": "FinSight AI API is running 🚀", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}

