# IndexOps Workbench

An end-to-end **Index Operations Support System** for learning and demonstrating index calculation, data validation, incident management, and operational workflows used by index providers like Solactive.

## Features

- **Index Calculation** — Equal-weight PR & NTR index calculation using Decimal precision
- **Data Ingestion** — CSV-based price, FX rate, and dividend data ingestion with raw data preservation
- **7-Rule Validation Engine** — Missing price, stale data, large deviation, duplicate detection, weight drift, and more
- **Publish Gate** — Automated APPROVED / BLOCKED / REVIEW_REQUIRED decisions with auto-incident creation
- **Incident Management** — Full lifecycle tracking (OPEN → INVESTIGATING → RESOLVED → CLOSED) with audit trails
- **Rebalance Support** — YAML-based constituent add/remove with automatic weight recalculation
- **React Dashboard** — Real-time monitoring with index charts, validation status, and incident overview
- **Scheduled Pipeline** — Daily automated calculate → validate → publish workflow

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0 (async), asyncpg |
| Frontend | React 18, Vite, TypeScript, Tailwind CSS, Zustand, Recharts |
| Database | PostgreSQL 16 |
| Scheduling | APScheduler |
| Testing | pytest, pytest-asyncio |
| Infrastructure | Docker Compose, GitHub Actions CI |

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OR Python 3.12 + Node.js 20 + PostgreSQL 16

### Option 1: Docker Compose (Recommended)

```bash
# Clone and start all services
docker-compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:5173
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

**Backend:**
```bash
cd backend
pip install poetry
poetry install

# Set up PostgreSQL and update .env
cp ../.env.example .env

# Run migrations
poetry run alembic upgrade head

# Start server
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
IndexOps Workbench/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST API routes
│   │   ├── models/          # SQLAlchemy ORM models (11+ tables)
│   │   ├── schemas/         # Pydantic v2 request/response schemas
│   │   ├── services/        # Business logic (calculation, validation, etc.)
│   │   ├── database/        # Async DB connection
│   │   ├── tasks/           # Scheduled pipeline jobs
│   │   └── utils/           # Logger, constants, Decimal helpers
│   ├── alembic/             # Database migrations
│   └── tests/               # Test suite
├── frontend/
│   └── src/
│       ├── components/      # Layout, dashboard, common components
│       ├── pages/           # Dashboard, Indices, Incidents, Validation, Rebalance
│       ├── store/           # Zustand state management
│       ├── services/        # Axios API client
│       ├── hooks/           # Custom React hooks
│       └── types/           # TypeScript interfaces
├── sample_data/             # CSV files for development
├── learning/                # 12 interview prep documents
├── runbooks/                # Operational runbooks
├── incident_postmortems/    # Example RCA documents
├── sql/                     # Reference SQL schema
└── docker-compose.yml
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/prices/ingest` | Upload price CSV |
| GET | `/api/v1/prices/` | Get prices (filter by ticker/date) |
| POST | `/api/v1/indices/calculate` | Calculate index for a date |
| GET | `/api/v1/indices/levels` | Get index level history |
| GET | `/api/v1/indices/latest` | Get latest index level |
| GET | `/api/v1/constituents/` | List active constituents |
| POST | `/api/v1/validation/run` | Run validation rules |
| GET | `/api/v1/validation/results` | Get validation results |
| POST | `/api/v1/incidents/` | Create incident |
| GET | `/api/v1/incidents/` | List incidents |
| PATCH | `/api/v1/incidents/{id}` | Update incident |
| POST | `/api/v1/publish/evaluate` | Evaluate publish gate |
| POST | `/api/v1/publish/approve` | Manual publish override |

## Daily Pipeline

```
Schedule (Mon-Fri, configurable hour) →
  1. Calculate index level (PR + NTR) → status: CANDIDATE
  2. Run 7 validation rules → PASS / FAIL / WARN
  3. Evaluate publish gate →
       All PASS → APPROVED → mark FINAL
       Any FAIL → BLOCKED → auto-create incident
       WARN only → REVIEW_REQUIRED → manual approval
```

## Learning Resources

The `learning/` folder contains 12 interview prep documents:

| # | Topic |
|---|-------|
| 00 | Domain Glossary |
| 01 | Index Calculation Deep Dive |
| 02 | Corporate Actions |
| 03 | Data Validation & Quality |
| 04 | Incident Management |
| 05 | Rebalancing Process |
| 06 | FX Handling |
| 07 | FastAPI Architecture |
| 08 | React Frontend Architecture |
| 09 | Database Design |
| 10 | Testing Strategy |
| 11 | System Design |

## Running Tests

```bash
cd backend
poetry run pytest -v
```

## Sample Data

Pre-loaded sample data in `sample_data/`:
- **17 constituents** (15 USD + SHEL in GBP + SAP in EUR)
- **8 trading days** of realistic OHLCV data
- **FX rates** for GBP/USD and EUR/USD
- **Dividends** for AAPL, MSFT, JNJ, PG
- **Corporate action** — NVDA 2:1 stock split
- **Holiday calendar** — 9 US market holidays
- **Rebalance config** — YAML template

## License

This project is for educational and interview preparation purposes.
