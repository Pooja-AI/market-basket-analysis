# Market Basket Analysis System

Association-rule mining platform for retail cross-sell and recommendation
strategy. Mines frequent itemsets with **Apriori** and **FP-Growth**
(mlxtend), serves them through a **FastAPI** backend backed by
**PostgreSQL** + **Redis**, tracks experiments in **MLflow**, and presents
results in a **React** dashboard.

## Architecture

```
                     ┌────────────────────┐
 Retail transactions │   React Dashboard   │  KPI strip, rule ledger,
   (CSV / API) ───▶  │  (Vite + Tailwind)  │  cross-sell lookup
                     └──────────┬─────────┘
                                │ REST (JSON)
                     ┌──────────▼─────────┐
                     │     FastAPI API     │  /datasets  /analyze  /rules
                     │  (app/main.py)      │  /recommend
                     └───┬───────┬────────┘
                         │       │
             ┌───────────▼┐   ┌──▼──────────┐
             │ PostgreSQL │   │    Redis     │  result cache, keyed by
             │ (datasets, │   │ (analyze     │  dataset + thresholds
             │ txns,      │   │  cache)      │
             │ runs,rules)│   └─────────────┘
             └────────────┘
                         │
                 ┌───────▼───────┐
                 │     MLflow     │  params/metrics per mining run
                 └────────────────┘
```

**Pipeline** (`app/mining_engine.py`): ingest transactions → one-hot encode
(`TransactionEncoder`) → mine frequent itemsets (Apriori or FP-Growth) →
generate association rules → filter by support/confidence/lift → persist +
cache → expose via API → drive recommendations.

## Quick start (Docker)

```bash
docker compose up --build
```

- API: http://localhost:8000 (docs at `/docs`)
- Frontend: http://localhost:5173
- MLflow UI: http://localhost:5000

## Quick start (local dev, no Docker)

Backend:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Uses SQLite automatically if DATABASE_URL is unset
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Then in the UI: click **Load Demo Data** (generates a realistic synthetic
grocery dataset), tune support/confidence/lift, and click **Run Analysis**.

## API reference

| Method | Path                              | Description                          |
|--------|-----------------------------------|---------------------------------------|
| POST   | `/api/v1/datasets/upload`         | Upload raw transactions               |
| POST   | `/api/v1/datasets/seed-demo?n=500`| Generate a synthetic demo dataset     |
| GET    | `/api/v1/datasets`                | List uploaded datasets                |
| POST   | `/api/v1/analyze`                 | Run Apriori/FP-Growth + rule mining   |
| GET    | `/api/v1/runs/{run_id}/rules`     | Fetch persisted rules for a run       |
| GET    | `/api/v1/runs/{run_id}/recommend` | Cross-sell lookup for a single item   |
| GET    | `/health`                         | Liveness check                        |

Example:

```bash
curl -X POST http://localhost:8000/api/v1/datasets/seed-demo?n=500

curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"dataset_id": 1, "algorithm": "apriori", "min_support": 0.05, "min_confidence": 0.3, "min_lift": 1.0}'
```

## Notes on production hardening

- Tighten CORS (`allow_origins`) to the real frontend origin(s).
- Put the API behind an auth layer / API gateway before exposing publicly.
- Redis and MLflow failures degrade gracefully (caching/tracking become
  no-ops) rather than crashing requests — remove that fallback if you want
  hard failures instead.
- For very large transaction volumes, move mining to a background worker
  (e.g. Celery/RQ) and poll for run completion instead of mining inline in
  the request.
