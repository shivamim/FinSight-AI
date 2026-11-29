# FinSight AI deployment

## Status

The repository contains a Vite/React frontend and a FastAPI/TensorFlow backend. Deployment configuration is provided, but a successful cloud build and end-to-end forecast have not yet been verified. No hosted service has been created.

## Frontend (Vercel)

1. Import this repository.
2. Set Root Directory to `src/frontend`.
3. Use the Vite preset, install with `npm ci` and build with `npm run build`.
4. Set `VITE_API_BASE_URL` to your Render backend HTTPS URL including the `/api` suffix.
5. Deploy and copy the exact production frontend origin.

## Backend (Render)

1. Create a Docker web service from the repository root.
2. Use the root Dockerfile and set the health check path to `/health`.
3. Set `CORS_ORIGINS` to the exact Vercel frontend origin (comma-separated for multiple origins).
4. Select a service with sufficient memory to load TensorFlow and train the existing models. Start with a private test deployment. The lowest-memory free instance may fail during model loading or training.
5. Confirm that `/health` and `/docs` respond before generating a forecast.

CORS is not authentication. Before opening the backend to the public, implement access control, forecast job limits, cache mutation authorization, and request throttling. Do not put secrets into frontend VITE_ variables.

## Persistence

Model weights and job state remain local to the existing backend. Ephemeral cloud instances may lose both during restarts. Supabase is not connected; evaluate durable model artifact storage, metadata and authentication before enabling persistent production workflows.

## Acceptance checks

- Search an NSE symbol and run regime/pattern analysis.
- Run LSTM, BiLSTM, GRU, CNN-LSTM and All & Compare.
- Verify forecast chart, CSV export and research desk values against the API result.
- Verify light/dark themes and mobile layout.
- Confirm cache listing and deletion in a controlled environment.
- Test failures, backend restarts and repeated requests.
- Confirm no original model, preprocessing or classifier behavior changes.

Historical quotes and forecasts are not a live market feed or verified investment recommendations.
