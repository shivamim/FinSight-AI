FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg \
    FINSIGHT_INFERENCE_ONLY=1 CUDA_VISIBLE_DEVICES=-1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements-serving.txt /app/requirements.txt
COPY src/backend/requirements.txt /app/backend-requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt -r backend-requirements.txt
COPY . /app
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn src.backend.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
