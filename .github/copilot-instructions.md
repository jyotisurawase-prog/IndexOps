# IndexOps Workbench — Copilot Instructions

## Project Overview

IndexOps Workbench is an **end-to-end Index Operations Support System** for learning and demonstrating index calculation, data validation, incident management, and operational workflows used by index providers (e.g., Solactive).

## Architecture

| Layer       | Stack                                                            |
|-------------|------------------------------------------------------------------|
| Backend     | Python 3.12, FastAPI, SQLAlchemy 2.0 (async), asyncpg, Alembic  |
| Frontend    | React 18, Vite 6, TypeScript 5.6, Tailwind CSS 3.4, Zustand 5, Recharts 2 |
| Database    | PostgreSQL 16                                                    |
| Scheduling  | APScheduler 3.x                                                 |
| Testing     | pytest + pytest-asyncio (backend), ESLint (frontend)             |
| Infra       | Docker Compose, GitHub Actions CI                                |

## Key Conventions

### Backend (Python / FastAPI)
- Use **async/await** everywhere — async routes, async SQLAlchemy sessions, async DB operations.
- Configuration via **pydantic-settings** (`app/config.py`), reads from `.env`.
- Database models inherit from a shared `Base` in `app/models/__init__.py`.
- Alembic migrations are async-aware (see `alembic/env.py`).
- Business logic lives in `app/services/`, not in routes.
- API routes under `app/api/v1/` — one file per domain (prices, indices, validation, incidents, publish, constituents, health).
- Use `Decimal` for all financial calculations — see `app/utils/decimal_utils.py`.
- Logging via **loguru** (`app/utils/logger.py`).
- Poetry is the package manager. No `requirements.txt`.

### Frontend (React / TypeScript)
- Pages in `src/pages/`, reusable components in `src/components/`.
- State management with **Zustand** stores in `src/store/`.
- API calls via **Axios** in `src/services/`.
- Tailwind CSS for styling, no CSS modules.
- React Router v6 for routing.

### Database
- 10 tables: constituents, prices, index_levels, validation_results, incidents, audit_log, fx_rates, dividends, rebalances, job_runs, publish_decisions.
- Reference DDL in `sql/schema.sql` — but Alembic is the source of truth for actual schema.
- No migrations have been generated yet (alembic/versions/ is empty).

### Testing
- Backend tests in `backend/tests/` using pytest-asyncio.
- CI runs ruff lint + pytest (backend) and eslint + tsc build (frontend).

## Project Status & Brainstorm

### What's Built (Code Exists)
- [x] Full project structure with clear separation of concerns
- [x] FastAPI app with lifespan, CORS, router setup
- [x] Async SQLAlchemy engine + session factory
- [x] Pydantic settings with `.env` support
- [x] 7 API route files (health, prices, indices, constituents, validation, incidents, publish)
- [x] 6 service files (calculation, ingestion, validation, incident, publish, rebalance)
- [x] 7+ SQLAlchemy models (constituent, price, index_level, validation_result, incident, audit_log, rebalance + related)
- [x] 4 Pydantic schema files (index, price, validation, incident)
- [x] React frontend with 5 pages (Dashboard, Indices, Incidents, Validation, Rebalance)
- [x] Zustand store, Axios API service, custom hooks
- [x] Docker Compose (postgres + backend + frontend)
- [x] GitHub Actions CI pipeline
- [x] Sample data CSVs (prices, constituents, fx_rates, dividends, holidays, corporate_actions)
- [x] Rebalance config YAML
- [x] 12 learning documents for interview prep
- [x] 3 incident postmortems, 3 runbooks
- [x] Comprehensive README

### What's NOT Done Yet
- [ ] `.env` file not created (only `.env.example` exists)
- [ ] No `poetry.lock` — dependencies never installed
- [ ] No `package-lock.json` — npm never installed
- [ ] No `.venv` — Python virtual environment not created
- [ ] No `node_modules/` — frontend deps not installed
- [ ] Alembic migrations empty — no initial migration generated
- [ ] Docker images never built
- [ ] No database running — PostgreSQL not started
- [ ] App never started / smoke-tested
- [ ] No `.env` for backend folder (Alembic needs connection string)

## Setup Plan (Next Steps)

### Phase 1: Environment Setup
1. Install prerequisites: Python 3.12, Node.js 20, Docker Desktop, Poetry, Git
2. Create `.env` from `.env.example`
3. Create Python venv + install backend deps via Poetry
4. Install frontend deps via npm
5. Start PostgreSQL (Docker or local)
6. Generate + run Alembic initial migration
7. Seed sample data

### Phase 2: Smoke Test
1. Start backend (`poetry run uvicorn app.main:app --reload`)
2. Start frontend (`npm run dev`)
3. Hit `/docs` — verify Swagger UI loads
4. Hit `/api/v1/health` — verify health check
5. Ingest sample prices CSV
6. Run index calculation
7. Run validation
8. Verify dashboard renders

### Phase 3: Docker Compose
1. `docker-compose up --build`
2. Verify all 3 services healthy
3. Test full pipeline end-to-end

### Phase 4: GitHub
1. Initialize git repo (if not done)
2. Create GitHub repo
3. Push code
4. Verify CI pipeline passes

## Coding Guidelines for Copilot
- When editing backend code, always use async patterns.
- Keep route handlers thin — delegate to services.
- Use `from decimal import Decimal` for financial math.
- When creating Alembic migrations, use `alembic revision --autogenerate -m "description"`.
- For new API endpoints, add both the route in `api/v1/` and schema in `schemas/`.
- Always match the existing code style (ruff-formatted, 120 char line length).
