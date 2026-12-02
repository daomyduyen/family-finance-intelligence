# Family Finance Intelligence (FFI) — MVP 0.1.0

A runnable starter for a personal + household finance planning product. Includes a FastAPI + SQLite API, responsive web dashboard, manual financial data entry, basic analytics, what-if simulation and immutable analysis history.

## Run with Docker (recommended)

```bash
docker compose up --build
```

- Web UI: http://localhost:8080
- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- The web container serves the responsive frontend; it calls `http://localhost:8000/api`.

For mobile-sized testing, open the same page in a mobile browser. This is not yet a native Android/iOS app.

## Run API without Docker

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
FFI_DB_PATH=./data/ffi.db uvicorn backend.main:app --reload
```

Then open `frontend/index.html` in a browser. If your browser blocks local file requests, serve the frontend:

```bash
python -m http.server 5500 --directory frontend
```

Open http://localhost:5500.

## Included features

- Seeded demo household and sample financial data.
- Add income/expense records.
- Add assets and liabilities.
- Add financial goals.
- Dashboard: income, expenses, net cash flow, savings rate, assets, liabilities, net worth, liquidity runway and heuristic health score.
- Category breakdown and rule-based recommendations.
- Deterministic what-if scenario calculator.
- Save analysis snapshots and inspect history.
- OpenAPI docs at `/docs`.

## Important MVP limitations

- Demo household only; no authentication, authorization, invitations or tenant security yet.
- SQLite is for local demonstration. Use PostgreSQL and migrations before cloud/public deployment.
- UI currently includes a lightweight rule-based assistant preview, not a connected LLM.
- No trained ML models are included. Forecasting is intentionally not enabled until adequate time-series data and backtesting exist.
- No bank integrations, payment execution, investment recommendations or regulated financial advice.
- Financial health score is an experimental heuristic, not a validated score.
- The demo dashboard aggregates available records; production analytics must use explicit reporting periods, monthly normalization, valuation dates and currency conversion rules.

## Next engineering milestones

1. Add authentication (OIDC), household RBAC and tenant isolation tests.
2. Move persistence to PostgreSQL with Alembic migrations; add automated tests.
3. Add CSV import/export, recurring records, budgets and report generation.
4. Add forecasting service with chronological backtesting and model registry.
5. Add governed LLM tool-calling gateway and prompt/model versioning.
6. Build Expo React Native apps against the same API.
7. Deploy with managed database, object storage, secrets, monitoring, backups and security review.

## Project structure

```text
backend/main.py              FastAPI routes and SQLite demo persistence
frontend/index.html           Responsive dashboard shell
frontend/styles.css           UI styling
frontend/app.js               Client navigation, API calls and forms
docs/PRD.md                   Product requirements
docs/ARCHITECTURE.md          Target architecture and decisions
docs/DATABASE_SCHEMA.sql      PostgreSQL target schema
Dockerfile                    API container
docker-compose.yml            Local API deployment
```

## Native mobile scaffold

A minimal Expo React Native client is in `mobile/`. It demonstrates a shared-API dashboard for Android/iOS. Configure `YOUR_API_HOST` before running. The first complete interactive MVP is the responsive web client; mobile CRUD and authentication are subsequent increments.
