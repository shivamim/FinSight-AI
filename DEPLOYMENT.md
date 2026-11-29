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

## Optional Groq research

Create a key at https://console.groq.com/keys. Before launching the backend in PowerShell:

```powershell
$env:GROQ_API_KEY = "YOUR_GROQ_API_KEY"
$env:GROQ_MODEL = "openai/gpt-oss-20b"
```

On Render configure GROQ_API_KEY, GROQ_MODEL and a strong RESEARCH_ACCESS_TOKEN in backend Environment settings. Authorized testers enter the access token in the AI council. Never put these secrets in VITE_ variables or Git. Forecast evidence and optional research questions are sent to Groq. Provider limits vary. Research tokens and the single-job limit are temporary safeguards, not full production authentication or per-user quotas. The training/cache endpoints still require production access controls. Verify live Groq requests, partial failures and evidence correctness before public deployment.

## Cortex persistent forecast memory

SQLite is used locally by default (`data/cortex.sqlite3`). The database is created on first use; never commit this file. On Render's ephemeral filesystem, the ledger is not durable.

For Supabase, create a project and use its PostgreSQL connection string (session pooler if direct IPv6 connectivity is unavailable). Add the following backend environment variables on Render:

- `CORTEX_DATABASE_URL`: PostgreSQL connection URI with SSL required (`sslmode=require`); keep it secret.
- `RESEARCH_ACCESS_TOKEN`: strong secret for authorized testers.

The backend creates the ledger table if its database role has permission. Use a dedicated database role with minimal privileges and do not expose the table through a public Supabase API. If using Supabase's public schema, enable row-level security on the table and grant no access to anon/authenticated roles; the backend connects directly to PostgreSQL. See the optional SQL migration in `supabase/cortex.sql`.

Generate All & Compare forecasts, navigate to Cortex, load the ledger, select a stored symbol and click Evaluate past outcomes after target dates pass. New forecasts also settle earlier exact-date records using returned history. Unresolved holiday dates are not mapped to other dates. There is no background scheduler; refreshing is manual or opportunistic on subsequent forecasts.

No forecasts are backfilled from known outcomes. Recommendations are advisory, not automatically applied to neural models. An eligible experimental shadow ensemble is tracked separately with its immutable policy snapshot; no neural model output is replaced. Supabase connectivity and real NSE refresh must be tested in your deployment.
