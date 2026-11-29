<div align="center">

# FinSight AI

### Deep learning-powered stock forecasting for the Indian equity market

Explore market trends, forecast stock prices, compare neural networks and turn historical market data into actionable research insights.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

[Features](#features) · [Prediction Models](#prediction-models) · [Getting Started](#getting-started) · [API](#api-reference) · [Roadmap](#roadmap)

</div>

---

## Overview

FinSight AI is an open-source stock market research platform focused on equities listed on India's National Stock Exchange (NSE). It combines historical market data, deep learning forecasts, signal classification, market regime analysis and interactive financial visualization in a single application.

Select a stock, choose a prediction model and generate estimates of its high, low and closing prices for the next five trading days. Compare all four neural networks using their reported RMSE metrics, explore candlestick patterns and review model-generated trading signals.

The platform includes both a browser-based dashboard and a command-line interface. It builds on an MIT-licensed forecasting codebase, with a redesigned research terminal and cloud deployment planned.

## Features

| Capability | Description |
| --- | --- |
| Five-day forecasting | Estimated high, low and closing prices for the next five trading days |
| Multiple neural networks | LSTM, BiLSTM, GRU and CNN-LSTM |
| Signal classification | Dedicated classifiers producing BUY, HOLD and SELL signals |
| Model comparison | Run all four algorithms and compare their reported RMSE |
| Market regime detection | Identify bullish, bearish and sideways market conditions |
| Model recommendation | Select an algorithm based on the detected market regime |
| Candlestick analysis | Detect active candlestick patterns and relate them to market conditions |
| Interactive charts | Historical OHLC visualization, forecast overlays and signal markers |
| Model cache management | Inspect, reuse, delete and purge cached model weights |
| Asynchronous forecasting | Submit prediction jobs and retrieve their progress through the API |
| Command-line interface | Run forecasting workflows directly from the terminal |

## Prediction Models

| Model | Architecture | Purpose |
| --- | --- | --- |
| LSTM | Long Short-Term Memory | Learn temporal dependencies in sequential market data |
| BiLSTM | Bidirectional LSTM | Capture context in both directions within historical input sequences |
| GRU | Gated Recurrent Unit | Model sequential patterns using a gated recurrent architecture |
| CNN-LSTM | Convolutional neural network combined with LSTM | Extract local features and learn temporal dependencies |

Each algorithm has a corresponding signal classifier. The existing training, preprocessing, forecasting and caching logic is retained during the rebranding phase.

RMSE measures prediction error; a lower reported RMSE does not establish profitability or guarantee future performance.

## System Architecture

```mermaid
flowchart TD
    A[Stock selection] --> B[FastAPI]
    B --> C[Historical market data]
    C --> D[Preprocessing and features]
    D --> E[Forecasting models]
    D --> F[Market regime and patterns]
    G[Model cache] <--> E
    E --> H[Price forecasts and signal classifiers]
    H --> I[Model comparison and results]
    F --> I
    I --> J[React dashboard or CLI output]
```

## Technology Stack

| Layer | Current implementation |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Financial visualization | Lightweight Charts, Matplotlib, mplfinance |
| Backend | FastAPI, Uvicorn |
| Deep learning | TensorFlow, Keras |
| Data processing | Pandas, NumPy, scikit-learn, statsmodels |
| Market data and indicators | nselib, TA-Lib |
| Storage | Local model artifact cache |
| Development | Python, Node.js, npm, Git |

## Getting Started

### Prerequisites

- Python 3.10 or a compatible newer version supported by the installed TensorFlow and TA-Lib releases
- Node.js and npm
- Git
- Internet access for retrieving market data
- Sufficient memory and disk space for training neural networks

### 1. Clone the repository

```bash
git clone https://github.com/shivamim/FinSight-AI.git
cd FinSight-AI
```

### 2. Set up Python

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r src/backend/requirements.txt
```

### 3. Install frontend dependencies

```bash
cd src/frontend
npm ci
cd ../..
```

### 4. Start the application

**Terminal 1: Backend (from repository root, with the virtual environment active)**

```bash
python -m uvicorn src.backend.main:app --reload --port 8000
```

**Terminal 2: Frontend (from repository root)**

```bash
cd src/frontend
npm run dev
```

| Service | Local URL |
| --- | --- |
| Web dashboard | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Interactive API documentation | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

Windows users can also run the included `start.bat` launcher from the repository root.

### Command-line mode

With the Python environment activated, run:

```bash
python main.py
```

## Usage

1. Search for an NSE stock symbol.
2. Choose LSTM, BiLSTM, GRU, CNN-LSTM or Run All.
3. Start a forecast and monitor the training or inference job.
4. Review estimated high, low and closing prices, signal classifications and market conditions.
5. Compare model errors and inspect the forecast chart.
6. Manage cached model weights or force retraining when required.

First-time training may take longer than inference using compatible cached weights. Execution time depends on the selected algorithm, data and available hardware.

## API Reference

The backend exposes REST endpoints with interactive OpenAPI documentation at `/docs`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check |
| GET | `/api/symbols?q=RELIANCE` | Search stock symbols |
| GET | `/api/historical/{symbol}` | Retrieve historical OHLC data |
| POST | `/api/regime/{symbol}` | Analyze market regime and patterns |
| POST | `/api/forecast` | Submit a forecasting job |
| GET | `/api/jobs/{job_id}` | Retrieve forecast status and results |
| GET | `/api/models/cached` | List cached model artifacts |
| GET | `/api/models/cached/{symbol}` | List cached models for a symbol |
| DELETE | `/api/models/cached/{symbol}` | Delete cached models for a symbol |
| DELETE | `/api/models/cached/{symbol}/{model}` | Delete a particular cached model |
| POST | `/api/models/cached/purge` | Purge expired artifacts |

Example forecast request body:

```json
{
  "symbol": "RELIANCE",
  "algorithm": "lstm",
  "force_retrain": false
}
```

Supported algorithm values: `lstm`, `bilstm`, `gru`, `cnn_lstm` and `all`.

The API returns a job ID which can be used to retrieve the job status and, when complete, the forecast results.

## Project Structure

```text
FinSight-AI/
├── models/
│   ├── classifiers/        # Model-specific signal classifiers
│   ├── base_model.py
│   ├── lstm.py
│   ├── bilstm.py
│   ├── gru.py
│   └── cnn_lstm.py
├── src/
│   ├── backend/
│   │   ├── routers/       # REST endpoints
│   │   ├── services/      # Forecasting and job orchestration
│   │   └── main.py
│   └── frontend/
│       └── src/           # Dashboard and API client
├── utils/                 # Shared forecasting utilities
├── config.py              # Model and runtime configuration
├── main.py                # CLI entry point
├── requirements.txt
├── start.bat
├── LICENSE
└── README.md
```

## Roadmap

- [x] Import the existing four-model forecasting engine and baseline application
- [x] Establish FinSight AI documentation and repository branding
- [ ] Verify the baseline application and all existing forecasting workflows
- [x] Redesign the interface as a responsive financial research dashboard
- [x] Add a deterministic research desk for model, market and risk interpretation
- [x] Add Vercel build configuration and API URL environment support
- [x] Add Render-compatible Dockerfile and configurable CORS
- [ ] Assess persistent model storage with Supabase if required
- [ ] Add production safeguards for forecast jobs and cache-management endpoints
- [ ] Validate model outputs and functionality after the redesign

The redesigned interface is committed; cloud deployment and build verification remain pending. See [deployment guide](DEPLOYMENT.md). The existing forecasting algorithms and model functionality will be preserved.

## Research Limitations

Stock prices are affected by unexpected events, liquidity, changing market conditions and information not represented in historical data. Model-generated forecasts and signals are uncertain estimates rather than guaranteed outcomes.

Independent out-of-sample evaluation, comparison against simple baselines and realistic transaction-cost analysis are necessary before assessing any trading strategy.

## Contributing

Issues and pull requests are welcome. When contributing, preserve the existing model behavior unless a change is explicitly proposed, document any API changes, and avoid committing credentials, environment secrets or generated model weights.

## License

Distributed under the [MIT License](LICENSE). Original copyright and permission notices are retained in the license file.

## Disclaimer

FinSight AI is intended for educational and quantitative research purposes. It does not provide personalized investment advice, guaranteed returns or verified trading recommendations. Users are responsible for their own financial decisions.

---

<div align="center">

**FinSight AI**

Intelligence for better market research.

</div>

## Agentic research council

Four Groq-backed specialist agents (forecast, technical, quantitative and risk) independently interpret completed server-side forecast evidence, followed by a supervisor. The UI supports research questions, progress, individual findings, synthesis and JSON export with evidence. Set `GROQ_API_KEY` on the backend; `GROQ_MODEL` optionally overrides `openai/gpt-oss-20b`. Render also requires `RESEARCH_ACCESS_TOKEN`. Run a forecast and select **AI council**. No live news or fundamental data is connected. Jobs are in-memory, expire after 30 minutes, and are limited to one active research job. See [deployment guide](DEPLOYMENT.md). Endpoints: GET /api/research/status, POST /api/research/jobs, GET /api/research/jobs/{job_id}.

## FinSight Cortex

Cortex records eligible predictions before their target date and stores the first forecast for each stock, model, engine version, origin, target and horizon. It evaluates observed NSE closes by exact date, compares the four models on common cases, and measures normalized MAE, directional accuracy and skill against the last-close baseline. A historical advisory model preference is available only after 20 distinct paired target dates and positive skill versus the baseline. The AI Council receives these scores as evidence [E5].

The Cortex page provides filtering by instrument, market regime and horizon, outcome refresh, scorecard and recent audit export. Forecasts are recorded automatically by the web API; future dates and absent trading-day outcomes are never scored. The CLI is unchanged. Existing model weights and forecast mathematics remain unchanged. When enough same-symbol, same-regime, same-horizon evidence exists, Cortex also creates a separately recorded experimental shadow closing-price ensemble, weighting positive-baseline-skill models by inverse normalized MAE. It persists the decision weights and historical score snapshot, and tracks its own realized error. Historical P90 absolute error is descriptive, not a calibrated prediction interval. No automatic retraining or demonstrated future improvement is claimed.

Local storage defaults to SQLite. Set `CORTEX_DATABASE_URL` to a PostgreSQL connection string for durable storage, including Supabase. See [deployment guide](DEPLOYMENT.md). Scores start empty and accumulate only from real, prospective predictions.
