<div align="center">

<img src="src/frontend/public/favicon.svg" alt="FinSight AI logo" width="76" height="76" />

# FinSight AI

### Agentic quantitative research for the Indian equity market

**Forecast. Reason. Evaluate. Adapt.**

Four neural forecasting models, a five-agent research council and a prospective prediction memory that measures performance against real market outcomes.

[![Frontend build](https://github.com/shivamim/FinSight-AI/actions/workflows/frontend.yml/badge.svg)](https://github.com/shivamim/FinSight-AI/actions/workflows/frontend.yml)
[![Research tests](https://github.com/shivamim/FinSight-AI/actions/workflows/research.yml/badge.svg)](https://github.com/shivamim/FinSight-AI/actions/workflows/research.yml)
[![MIT License](https://img.shields.io/badge/License-MIT-087f73)](LICENSE)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![Groq](https://img.shields.io/badge/LLM-Groq-F55036)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?logo=postgresql&logoColor=white)

[Overview](#overview) · [Architecture](#system-architecture) · [AI Council](#agentic-research-council) · [Cortex](#finsight-cortex) · [Quick Start](#quick-start) · [API](#api-reference) · [Deployment](#deployment)

</div>

---

## Overview

FinSight AI is an open-source quantitative research terminal for equities listed on India's National Stock Exchange (NSE). It integrates deep learning, technical market analysis, bounded multi-agent reasoning and persistent prospective forecast evaluation into a single research workflow.

Most forecasting demonstrations stop at generating a prediction. FinSight AI extends that workflow by recording eligible forecasts before their target dates, comparing them with subsequently observed prices and using historical evidence to inform experimental model selection.

The platform separates **numerical prediction**, **language-model interpretation** and **outcome evaluation**. Neural networks generate price estimates; research agents interpret the evidence; Cortex evaluates what actually happened. An LLM never substitutes its own invented price for the forecasting engine.

| Forecasting | Agentic research | Adaptive intelligence |
| --- | --- | --- |
| Four neural architectures | Four specialist agents and one supervisor | Persistent prediction memory |
| Five-session high, low and close estimates | Groq-powered interpretation | Exact-date outcome evaluation |
| Market regimes and signal classifiers | Evidence register and report export | Baseline comparison and shadow ensemble |

**Project status:** The core implementation and automated frontend/research checks are in place. Live data integration, real provider requests, cloud database connectivity and production deployment still require acceptance testing. No live hosted URL or verified investment-performance claim is published.

## System Architecture

```mermaid
flowchart TD
    U[Research terminal] --> API[FastAPI]
    API --> D[NSE historical equity data]
    D --> P[Preprocessing and market indicators]
    P --> M[Four neural forecasting models]
    P --> R[Regime and candlestick analysis]
    C[(Model artifact cache)] <--> M
    M --> F[Forecasts and classifier signals]
    F --> E[Quantitative evidence]
    R --> E
    F --> L[(Cortex prediction ledger)]
    D --> O[Exact-date outcome evaluator]
    L --> O
    O --> S[Paired model scorecard]
    S --> A[Adaptive selection policy]
    A --> X[Experimental shadow ensemble]
    M --> X
    X --> L
    E --> G[Four Groq research specialists]
    S --> G
    G --> H[Research supervisor]
    H --> B[Evidence-linked research report]
    B --> U
    S --> U
    F --> U
```

### Design principles

- **Grounding:** Numerical outputs come from observed market records and the forecasting engine, not invented LLM data.
- **Separation of concerns:** Forecasting remains available without a Groq API key; memory failures do not suppress the original model result.
- **Prospective evaluation:** Only eligible forecasts recorded before target dates are evaluated.
- **Comparable evidence:** Models are ranked on matching instruments, origins, targets, regimes and horizons.
- **Transparency:** Historical scores, recorded predictions, experimental ensemble weights and research evidence are inspectable.
- **Conservative adaptation:** The four original neural models remain unchanged; adaptive estimates run in a separate shadow workflow.

## Research Terminal

| Workspace | Capabilities |
| --- | --- |
| Research Terminal | Symbol search, recent instruments, forecast configuration, historical close and projected close, neural forecasts, interactive financial charts, technical patterns, CSV export and deterministic research briefs |
| AI Council | Optional research question, asynchronous agent workflow, individual specialist findings, supervisor synthesis, expandable source evidence and JSON export |
| Cortex | Stored prediction records, instrument/regime/horizon filters, outcome refresh, comparative scorecard, adaptive preference, shadow performance and recent audit export |
| Model Vault | View trained model artifacts, reuse cached weights, inspect cache metadata and remove selected or expired models |

The responsive React interface supports dark and light themes. Historical prices and forecasts are clearly distinguished; the dashboard does not simulate live quotes.

## Neural Forecasting Engine

FinSight AI preserves four neural forecasting architectures and their corresponding signal classifiers.

| Model | Architecture | Research purpose |
| --- | --- | --- |
| LSTM | Long Short-Term Memory | Sequential dependencies in historical price data |
| BiLSTM | Bidirectional LSTM | Context across historical input sequences |
| GRU | Gated Recurrent Unit | Gated recurrent sequence modelling |
| CNN-LSTM | Convolutional layers with LSTM | Local feature extraction and temporal modelling |

### Forecast workflow

1. Retrieve historical NSE equity records.
2. Preprocess data and construct model inputs.
3. Load compatible cached weights or train the selected neural model.
4. Estimate high, low and closing prices for five future business-day dates.
5. Return model-reported RMSE and market regime.
6. For single-model runs, generate model-specific BUY, HOLD or SELL classifier signals.
7. For **All & Compare**, run all four forecast models and compare reported errors. The existing comparison mode does not run the four signal classifiers.
8. Record eligible results in Cortex through the web forecast API.

The existing engine generates future dates using business days rather than an independently verified NSE holiday calendar. A forecast date may therefore fall on a market holiday; Cortex leaves dates without exact observed prices unresolved.

Reported model RMSE is distinct from Cortex's subsequently realized forecast error. A low model-reported RMSE does not establish out-of-sample accuracy or profitability.

## Agentic Research Council

FinSight AI uses a lightweight, custom Python orchestration layer with Groq's OpenAI-compatible inference API. Four specialist LLM calls analyze the evidence with bounded parallelism, followed by a supervisor call that synthesizes available findings.

| Agent | Responsibility |
| --- | --- |
| Forecast Strategist | Interpret the estimated price path, classifier signals and inconsistent forecast values |
| Technical Analyst | Review historical returns, moving averages, simple RSI and market regime |
| Quantitative Reviewer | Compare reported RMSE, model disagreements and historical reliability evidence |
| Risk Officer | Review historical volatility, drawdown, uncertainty and missing information |
| Research Supervisor | Reconcile specialist observations, examine conflicting findings and summarize evidence and limitations |

### Evidence register

| Reference | Evidence supplied to agents |
| --- | --- |
| E1 | Historical closes, returns, moving averages, simple RSI and market regime |
| E2 | Neural forecasts, classifier outputs and reported model errors |
| E3 | Historical volatility, drawdown and model disagreement |
| E4 | Data limitations and research constraints |
| E5 | Cortex prospective performance and available experimental shadow forecasts |

The research agents are instructed to cite these source identifiers. Their commentary remains fallible and should be checked against the evidence register.

### Execution characteristics

- Default configurable Groq model: `openai/gpt-oss-20b`.
- Up to two simultaneous specialist requests, followed by supervisor synthesis.
- Optional research question of up to 400 characters.
- One active research job per backend process, with polling and duplicate-request reuse.
- Completed research jobs are retained temporarily in memory, with a 30-minute expiry.
- Partial reports are returned when individual specialists or the supervisor fail.
- Reports and evidence can be exported as JSON.

This is a bounded multi-agent research workflow, not unrestricted autonomous trading or an external-tool browsing agent. Live news, financial statements and broker execution are not connected.

## FinSight Cortex

### Persistent memory and prospective evaluation

Cortex is the feedback layer that turns eligible forecasts into a measurable historical track record.

```mermaid
flowchart LR
    A[Issue forecast] --> B[Record first eligible prediction]
    B --> C[Await target date]
    C --> D[Match observed NSE close]
    D --> E[Compute realized error]
    E --> F[Compare matching model cases]
    F --> G{Enough evidence and positive skill?}
    G -->|No| H[Continue collecting evidence]
    G -->|Yes| I[Advisory model preference]
    I --> J[Experimental weighted close forecast]
    J --> B
```

Each prediction record contains its instrument, model, engine fingerprint, origin date, target date, forecast horizon, regime, issue timestamp, job identifier, original close and predicted prices. Once an exact observed close is available, Cortex records the outcome.

The application keeps the first eligible prediction for each unique record key. Future targets, already-known dates and stale historical inputs are excluded from inappropriate evaluation. Realized scores are not manufactured or backfilled using known future outcomes.

### Model performance metrics

| Metric | Interpretation |
| --- | --- |
| Normalized MAE | Absolute closing-price error divided by the origin close, expressed as a percentage and averaged across cases |
| Naive baseline MAE | Equivalent error for a forecast that simply repeats the origin close |
| Skill vs. naive | Percentage reduction in normalized error relative to the last-close baseline, when baseline error is positive |
| Directional accuracy | Fraction of cases in which predicted and observed changes from origin have the same sign |
| Historical P90 absolute error | Empirical 90th percentile of normalized absolute errors, when the minimum date requirement is met |

The comparison uses cases shared by all four original models. It deduplicates repeated stock/target combinations and requires at least **20 distinct paired target dates** and positive baseline skill before presenting an advisory model preference.

### Adaptive shadow ensemble

When sufficient realized evidence exists for the same stock, market regime and forecast horizon, Cortex may generate a separate experimental closing-price forecast.

Positive-baseline-skill models receive normalized inverse-error weights:

```text
raw_weight(model) = 1 / max(normalized_MAE_pct(model), 0.05)
weight(model)     = raw_weight(model) / sum(raw_weights)
shadow_close      = sum(weight(model) * predicted_close(model))
```

The forecast and its selection-policy snapshot are stored for independent prospective evaluation. The neural outputs are never overwritten, and the policy does not retrain the underlying models.

Historical P90 error is a descriptive statistic, not a calibrated predictive interval. The adaptive policy is an experiment; improved future performance has not been established.

### Persistence

- **SQLite:** Default local storage at `data/cortex.sqlite3`.
- **PostgreSQL:** Optional durable database using `CORTEX_DATABASE_URL`, including Supabase.
- **Forecast ledger:** `finsight_cortex_forecasts`.
- **Shadow policy snapshots:** `finsight_cortex_policies`.

Outcome evaluation runs when matching historical data is returned by new forecasts or when an authorized user requests a refresh. The manual refresh checks a recent 90-day window. There is no background scheduler, and older missing records or exchange holidays can remain unresolved. Audit exports contain the recent displayed ledger rather than a complete database backup.

## Technology Stack

| Layer | Technology |
| --- | --- |
| User interface | React, TypeScript, Vite, Tailwind CSS, Lucide |
| Financial visualization | Lightweight Charts, Matplotlib, mplfinance |
| Backend | FastAPI, Uvicorn, Pydantic |
| Neural networks | TensorFlow, Keras |
| Quantitative processing | NumPy, Pandas, scikit-learn, statsmodels, TA-Lib |
| Market data | nselib |
| LLM inference | Groq, configurable GPT-OSS model |
| Orchestration | Custom Python specialist-supervisor workflow |
| Persistence | SQLite, PostgreSQL, psycopg |
| Deployment configuration | Vercel, Render-compatible Dockerfile |
| Continuous integration | GitHub Actions, Python unittest, TypeScript/Vite build |

## Quick Start

### Prerequisites

Use Python 3.11 (the Dockerfile and research CI use this version), Node.js 22 (the frontend CI version), npm and Git. A compatible TensorFlow and TA-Lib installation, network access to market data and sufficient memory for model training are required.

### 1. Clone and create a Python environment

```bash
git clone https://github.com/shivamim/FinSight-AI.git
cd FinSight-AI
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install both sets of Python dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r src/backend/requirements.txt
```

### 2. Configure optional AI research

Create an API key at [Groq Console](https://console.groq.com/keys).

Windows PowerShell:

```powershell
$env:GROQ_API_KEY = "YOUR_GROQ_API_KEY"
$env:GROQ_MODEL = "openai/gpt-oss-20b"
```

macOS / Linux:

```bash
export GROQ_API_KEY="YOUR_GROQ_API_KEY"
export GROQ_MODEL="openai/gpt-oss-20b"
```

Skip this step to use the original forecasting features and Cortex without LLM commentary. API keys are backend-only secrets. Forecast evidence and research questions are sent to Groq when a report is requested.

### 3. Start the backend

From the repository root, in the activated Python environment:

```bash
python -m uvicorn src.backend.main:app --reload --host 127.0.0.1 --port 8000
```

### 4. Start the frontend

Open a second terminal in the repository root:

```bash
cd src/frontend
npm ci
npm run dev
```

| Service | Local address |
| --- | --- |
| Research terminal | http://localhost:5173 |
| FastAPI backend | http://localhost:8000 |
| OpenAPI documentation | http://localhost:8000/docs |
| Backend health | http://localhost:8000/health |

Windows users can also launch both services with `start.bat` after installing dependencies. The existing standalone CLI is available via `python main.py`; Cortex automatic recording is integrated into the web API, not the CLI.

### First research workflow

1. Select an NSE-listed equity, such as RELIANCE or INFY.
2. Choose a single neural model or **All & Compare**.
3. Generate the forecast and inspect the results and charts.
4. Open **AI Council** and generate a research report if Groq is configured.
5. Open **Cortex** to inspect recorded forecasts.
6. Once target dates have passed, select the stored instrument and evaluate outcomes.

A new database starts without a track record. No accuracy percentages or adaptive weights are displayed as established performance before sufficient actual outcomes have been collected.

## Configuration

| Variable | Location | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | Backend | Optional LLM provider credential |
| `GROQ_MODEL` | Backend | Model override; default `openai/gpt-oss-20b` |
| `RESEARCH_ACCESS_TOKEN` | Backend | Shared tester credential for protected AI Council and Cortex routes; required on Render |
| `CORTEX_DATABASE_URL` | Backend | Optional PostgreSQL DSN for persistent prediction memory |
| `CORTEX_SQLITE_PATH` | Backend | Override local SQLite file location |
| `CORS_ORIGINS` | Backend | Comma-separated allowed frontend origins |
| `PORT` | Backend | Container listening port, supplied by hosting platform |
| `VITE_API_BASE_URL` | Frontend | Backend HTTPS URL including `/api`; defaults to local Vite proxy when unset |

Never commit credentials or place a backend secret in a `VITE_` variable. Frontend variables are public at build time. See [DEPLOYMENT.md](DEPLOYMENT.md) for cloud configuration.

## API Reference

All functional endpoints are exposed under `/api`. The health endpoint and interactive documentation are at `/health` and `/docs`.

### Market data and forecasting

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/symbols?q=RELIANCE` | Search equity symbols and companies |
| GET | `/api/historical/{symbol}` | Retrieve historical OHLC records |
| POST | `/api/regime/{symbol}` | Analyze market regime and patterns |
| POST | `/api/forecast` | Submit a forecast job |
| GET | `/api/jobs/{job_id}` | Poll forecast progress and retrieve results |

Example forecast request:

```json
{
  "symbol": "RELIANCE",
  "algorithm": "all",
  "force_retrain": false
}
```

Algorithms: `lstm`, `bilstm`, `gru`, `cnn_lstm`, `all`. The server returns a job identifier; poll the associated job until it finishes or returns an error.

### AI Council

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/research/status` | Read research configuration status |
| POST | `/api/research/jobs` | Submit a research job for a completed forecast |
| GET | `/api/research/jobs/{job_id}` | Poll specialist and supervisor workflow |

Example research request:

```json
{
  "forecast_job_id": "COMPLETED_FORECAST_JOB_ID",
  "question": "How consistent are the model forecasts with the observed market regime?"
}
```

### Cortex

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/cortex/status` | Read storage and access configuration |
| GET | `/api/cortex/overview` | Read ledger, scores and adaptive policy summary |
| POST | `/api/cortex/refresh/{symbol}` | Retrieve and match available past outcomes |

Overview query parameters: optional `symbol`, optional `regime` (`BULL`, `BEAR`, `SIDEWAYS`, `UNKNOWN`) and `horizon` (1 to 5; default 5).

Protected research and Cortex endpoints require the `X-Research-Token` header when a shared access token is configured.

### Model Vault

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/models/cached` | List trained model artifacts |
| GET | `/api/models/cached/{symbol}` | List artifacts for an instrument |
| DELETE | `/api/models/cached/{symbol}` | Remove instrument artifacts |
| DELETE | `/api/models/cached/{symbol}/{model_name}` | Remove a selected artifact |
| POST | `/api/models/cached/purge` | Remove expired artifacts |

All non-public API routes are protected by the shared beta token when configured (mandatory on Render); additional per-user access controls are required before public exposure.

## Repository Structure

```text
FinSight-AI/
├── .github/workflows/                # Frontend and research CI
├── models/                           # Four neural architectures
│   └── classifiers/                  # Model-specific signal classifiers
├── src/
│   ├── backend/
│   │   ├── routers/
│   │   │   ├── forecast.py
│   │   │   ├── analysis.py
│   │   │   ├── data.py
│   │   │   ├── cache.py
│   │   │   ├── research.py
│   │   │   └── cortex.py
│   │   ├── services/
│   │   │   ├── nse_service.py         # Forecast integration
│   │   │   ├── job_manager.py         # Forecast execution
│   │   │   ├── agentic_research.py    # Multi-agent orchestration
│   │   │   └── cortex.py              # Ledger and adaptive policy
│   │   ├── requirements.txt
│   │   └── main.py
│   └── frontend/
│       ├── public/
│       ├── src/
│       │   ├── api/
│       │   ├── components/
│       │   │   ├── AgentDesk.tsx
│       │   │   ├── ResearchBrief.tsx
│       │   │   └── ForecastChart.tsx
│       │   ├── hooks/
│       │   ├── pages/
│       │   │   ├── Home.tsx
│       │   │   ├── Cortex.tsx
│       │   │   └── CacheDashboard.tsx
│       │   └── types/
│       └── vercel.json
├── supabase/cortex.sql                # Optional PostgreSQL provisioning
├── test/                             # Existing and new research tests
├── utils/                            # Data, regime, patterns and model cache
├── visualization/                    # CLI visualization
├── config.py                         # Original model configuration
├── main.py                           # Standalone CLI
├── Dockerfile                        # Backend container
├── DEPLOYMENT.md                      # Cloud setup and acceptance checks
├── CONTRIBUTING.md
└── LICENSE
```

## Testing and Reproducibility

Run lightweight research and Cortex unit tests without requesting Groq inference:

```bash
python -m unittest discover -s test -p test_agentic_research.py
python -m unittest discover -s test -p test_cortex.py
```

Build the production frontend:

```bash
cd src/frontend
npm ci
npm run build
```

The automated checks cover evidence calculations, mocked agent orchestration and provider failures, first-record persistence, duplicate prevention, prospective-date eligibility, exact-date settlement, paired comparison, minimum evidence requirements and shadow policy persistence.

The broader forecasting test suite is available in [test/README.md](test/README.md). Real NSE requests, live Groq inference, cloud PostgreSQL and end-to-end training workflows require separate integration testing. Passing unit tests is not evidence of profitable stock predictions.

## Deployment

Cloud inference requires a parity-verified ONNX bundle for every supported symbol/model pair. Train offline with `requirements-export.txt`, then upload the ZIP to private Supabase Storage. Unsupported or stale artifacts fail explicitly; the service never trains on request. See [offline model publishing](ONNX_DEPLOYMENT.md).

| Service | Role | Configuration |
| --- | --- | --- |
| Vercel | Frontend hosting | Root directory `src/frontend`, Vite build, output `dist` |
| Render | FastAPI and ONNX Runtime CPU | Root Dockerfile, health check `/health`, backend environment secrets |
| Supabase | Durable Cortex ledger | Optional PostgreSQL connection with SSL and restricted database permissions |

Follow the [deployment guide](DEPLOYMENT.md) and optional [database migration](supabase/cortex.sql).

The controlled beta has been hosted on Render and Vercel; the ONNX migration still requires real trained artifacts and end-to-end verification. The Dockerfile installs serving dependencies only, not TensorFlow. Training and model conversion are performed offline. In-memory jobs are not made durable by the Cortex database. The private beta uses a shared token, bounded forecast queue and process-level rate limits. Public multi-user deployment still requires individual authentication, quotas and ownership controls.

## Research Boundaries

FinSight AI is a research application, not an investment adviser or an automated trading service.

- Historical observations are not a live market feed.
- Market holidays, corporate actions and provider data quality can affect evaluation.
- Signal scores are not calibrated probabilities, and descriptive historical error is not a future confidence interval.
- The prospective ledger is subject to storage availability, recorded-case coverage and model version changes.
- Shadow forecasts are experimental and may underperform simpler alternatives.
- Agent commentary can contain unsupported interpretations despite grounding instructions.
- There is no verified trading strategy backtest including execution costs, slippage and liquidity constraints.
- No live news, fundamentals, brokerage integration or automatic order execution is implemented.

## Roadmap

- [x] Four-model deep learning forecasting and existing signal classifiers
- [x] Responsive financial research terminal and model vault
- [x] Deterministic research brief and Groq-backed AI Council
- [x] Persistent Cortex ledger and exact-date outcome evaluation
- [x] Paired model reliability, adaptive preference and experimental shadow forecasts
- [x] SQLite and PostgreSQL storage options
- [x] Automated frontend and research/Cortex checks
- [x] Vercel and Render deployment configuration
- [ ] Verify live NSE forecasts, Groq responses and PostgreSQL connectivity
- [x] Implement shared beta access and process-level request/queue limits
- [ ] Implement individual authentication, ownership and distributed quotas
- [ ] Complete controlled cloud deployment and end-to-end acceptance testing
- [ ] Accumulate prospective performance evidence
- [ ] Assess calibration, exchange-calendar alignment and scheduled outcome refresh

## Contributing

Contributions, issue reports and research discussions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Preserve forecast behavior unless proposing an explicitly documented model change; keep secrets, downloaded data and generated artifacts out of Git; add tests for new research and evaluation logic.

## License

FinSight AI is distributed under the [MIT License](LICENSE). The original copyright and permission notices for the underlying open-source forecasting code are retained.

---

<div align="center">

**FinSight AI**

*Intelligence measured by evidence, not promises.*

</div>
