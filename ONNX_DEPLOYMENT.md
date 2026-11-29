# Offline training and ONNX deployment

The default Render Docker image installs only serving dependencies. It cannot import TensorFlow or train weights. Local non-Docker training remains available with the original requirements.

## 1. Train and validate the first symbol offline

Use a separate Python 3.11 environment on a PC with adequate memory, or a suitable notebook. Do not install the export dependencies on Render.

Windows PowerShell from the cloned repository:

~~~powershell
git pull origin main
py -3.11 -m venv .venv-export
.\.venv-export\Scripts\python.exe -m pip install --upgrade pip
.\.venv-export\Scripts\python.exe -m pip install -r requirements-export.txt
.\.venv-export\Scripts\python.exe scripts/export_onnx.py --symbols TCS --algorithms lstm
~~~

Linux: replace the Python executable above with .venv-export/bin/python.

The export script trains the original regression and classifier architectures, converts both graphs to ONNX, retains the original fitted MinMaxScaler parameters as JSON, verifies graph outputs and recursive five-day prices and signals against Keras, and writes a ZIP only if parity checks pass. It uses the original configured epoch counts and early stopping, so actual training may take substantial time. Real data retrieval and model export must succeed; no fake or randomly trained artifact is supplied for deployment.

Output: onnx_artifacts/TCS/lstm.zip

Once the first bundle works, export all models with:

~~~powershell
.\.venv-export\Scripts\python.exe scripts/export_onnx.py --symbols TCS
~~~

This creates lstm.zip, bilstm.zip, gru.zip and cnn_lstm.zip under TCS. All & Compare requires all four artifacts trained through the same historical date.

## 2. Store artifacts privately

In the existing Supabase project, create a private Storage bucket called finsight-models. Create folder TCS and upload lstm.zip. Do not make the bucket public. Each symbol gets its own folder, with one ZIP per algorithm. Never upload Keras or pickle files.

## 3. Render environment

Set these variables in Render, not Vercel:

- MODEL_STORAGE_URL: the Supabase HTTPS project origin (e.g. https://PROJECT_REF.supabase.co; no path).
- MODEL_STORAGE_BUCKET: finsight-models.
- MODEL_STORAGE_KEY: server-only legacy Supabase service_role JWT for authenticated Storage reads. Treat it as a highly privileged secret; do not share or commit it. Prefer a dedicated least-privilege Storage credential with read-only access when available.
- FINSIGHT_INFERENCE_ONLY: 1 (already set in Docker).
- MODEL_MAX_AGE_DAYS: 30 (optional, measured from training-data end to latest historical input).

Keep existing CORS, Groq, database and beta access settings. A local development artifact directory can be configured with FINSIGHT_ARTIFACT_DIR (default onnx_artifacts). This directory is ignored by Git and the Docker build.

## 4. Test

After the updated Render service and Vercel frontend are live, select TCS and LSTM. Force retrain is disabled. Verify prices, signal, chart, training-date provenance, AI Council and Cortex. Check Render peak memory during inference. Unsupported symbols, missing bundles and stale weights fail with explicit errors. No on-request fallback training.

The reported RMSE comes from the offline training snapshot. It is not a realized out-of-sample accuracy metric. Cortex continues to record new prospective predictions; the ONNX serving policy has a separate engine fingerprint. Artifact hashes identify weights in each forecast response. Refresh weights offline periodically. All dates, forecasts and agent reports still require real market/provider integration testing.
