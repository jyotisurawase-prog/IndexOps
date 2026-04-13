# 🏛️ System Design — The Complete Architecture

> **Goal:** Understand how all the pieces of IndexOps Workbench fit together, and be able to explain the architecture in an interview.

---

## 📚 The 30-Second Overview

```
  ╔═══════════════════════════════════════════════════════════════╗
  ║                                                               ║
  ║  IndexOps Workbench is a system that:                         ║
  ║                                                               ║
  ║  1. INGESTS stock price data (CSV files)                      ║
  ║  2. CALCULATES index levels (PR and NTR)                      ║
  ║  3. VALIDATES the results (7 quality checks)                  ║
  ║  4. PUBLISHES the index (if validation passes)                ║
  ║  5. MANAGES incidents (when things go wrong)                  ║
  ║                                                               ║
  ║  Built with: FastAPI + React + PostgreSQL + Docker            ║
  ║                                                               ║
  ╚═══════════════════════════════════════════════════════════════╝
```

---

## 🏗️ Architecture Diagram — How Everything Connects

```
  ┌──────────────────────────────────────────────────────────────────┐
  │                                                                  │
  │  ┌──────────────────────┐         ┌──────────────────────┐      │
  │  │   📊 REACT FRONTEND  │         │   📁 CSV FILES       │      │
  │  │   (Dashboard)         │         │   (Data Source)       │      │
  │  │                      │         │                      │      │
  │  │  - View index levels │         │  - prices.csv        │      │
  │  │  - View incidents    │         │  - fx_rates.csv      │      │
  │  │  - Run calculations  │         │  - dividends.csv     │      │
  │  │  - Run validation    │         │                      │      │
  │  └────────┬─────────────┘         └───────┬──────────────┘      │
  │           │                                │                     │
  │           │ HTTP (JSON)                    │ Upload              │
  │           │                                │                     │
  │  ┌────────▼────────────────────────────────▼──────────────────┐ │
  │  │                                                            │ │
  │  │                 🐍 FASTAPI BACKEND                          │ │
  │  │                                                            │ │
  │  │  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐ │ │
  │  │  │  API Routes  │  │  Services    │  │  Scheduler       │ │ │
  │  │  │  (endpoints) │  │  (logic)     │  │  (daily auto)    │ │ │
  │  │  │             │  │             │  │                  │ │ │
  │  │  │ /prices     │──│ ingestion   │  │ calculate daily  │ │ │
  │  │  │ /indices    │──│ calculation │  │ validate daily   │ │ │
  │  │  │ /validation │──│ validation  │  │ publish daily    │ │ │
  │  │  │ /incidents  │──│ incidents   │  │                  │ │ │
  │  │  │ /publish    │──│ publish     │  │                  │ │ │
  │  │  │ /rebalance  │──│ rebalance   │  │                  │ │ │
  │  │  └─────────────┘  └──────────────┘  └──────────────────┘ │ │
  │  │                          │                                 │ │
  │  └──────────────────────────┼─────────────────────────────────┘ │
  │                             │                                    │
  │                             │ SQL (async)                        │
  │                             │                                    │
  │  ┌──────────────────────────▼─────────────────────────────────┐ │
  │  │                                                            │ │
  │  │                 🐘 POSTGRESQL DATABASE                      │ │
  │  │                                                            │ │
  │  │  constituents │ prices │ index_levels │ validation_results │ │
  │  │  incidents    │ audit_logs │ fx_rates │ dividends          │ │
  │  │                                                            │ │
  │  └────────────────────────────────────────────────────────────┘ │
  │                                                                  │
  │  ┌──────────────────────────────────────────────────────────┐   │
  │  │  🐳 DOCKER COMPOSE                                       │   │
  │  │  Container 1: FastAPI backend (port 8000)                │   │
  │  │  Container 2: PostgreSQL database (port 5432)            │   │
  │  │  Container 3: React frontend (port 3000)                 │   │
  │  └──────────────────────────────────────────────────────────┘   │
  │                                                                  │
  └──────────────────────────────────────────────────────────────────┘
```

---

## 🔄 The Daily Pipeline — What Happens Every Day

```
  4:00 PM — Markets Close

  4:30 PM — PIPELINE STARTS (automatic via scheduler)
  ════════════════════════════════════════════════════

  STEP 1: INGEST 📥
  ┌──────────────────────────────────────────────────────┐
  │  Read CSV files:                                     │
  │  • prices.csv → 17 stock closing prices              │
  │  • dividends.csv → any dividends for today           │
  │  • fx_rates.csv → GBP/USD and EUR/USD rates          │
  │                                                      │
  │  Clean data:                                         │
  │  • Filter to active constituents only                │
  │  • Store raw data for audit (raw_prices table)       │
  │  • Store cleaned data (prices table)                 │
  │                                                      │
  │  Time: ~30 seconds                                   │
  └──────────────────────────────────────────────────────┘
               │
               ▼
  STEP 2: CALCULATE 🧮
  ┌──────────────────────────────────────────────────────┐
  │  For each constituent:                               │
  │  1. Get today's price and yesterday's price          │
  │  2. Convert to USD if needed (SHEL, SAP)             │
  │  3. Calculate return (today - yesterday) / yesterday │
  │                                                      │
  │  For the index:                                      │
  │  4. Weight all returns equally (1/17 each)           │
  │  5. Sum weighted returns = portfolio return           │
  │  6. New PR level = Previous × (1 + portfolio return) │
  │  7. Add dividend adjustments for NTR                 │
  │  8. Save as CANDIDATE status                         │
  │                                                      │
  │  Time: ~2 seconds                                    │
  └──────────────────────────────────────────────────────┘
               │
               ▼
  STEP 3: VALIDATE ✅
  ┌──────────────────────────────────────────────────────┐
  │  Run 7 validation rules:                             │
  │  □ Missing Price       → PASS/FAIL                   │
  │  □ Stale Price         → PASS/WARN                   │
  │  □ Constituent Count   → PASS/FAIL                   │
  │  □ Large Deviation     → PASS/WARN                   │
  │  □ Duplicate Dividend  → PASS/FAIL                   │
  │  □ Stale FX            → PASS/WARN                   │
  │  □ Weight Drift        → PASS/WARN                   │
  │                                                      │
  │  Save all results to validation_results table        │
  │                                                      │
  │  Time: ~1 second                                     │
  └──────────────────────────────────────────────────────┘
               │
               ▼
  STEP 4: PUBLISH GATE 🚦
  ┌──────────────────────────────────────────────────────┐
  │  Read validation results:                            │
  │                                                      │
  │  All 7 PASS → APPROVED → Status → FINAL → PUBLISH! │
  │  Any FAIL   → BLOCKED  → Auto-create incident       │
  │  Only WARNs → REVIEW   → Dashboard shows alert      │
  │                                                      │
  │  Time: instant                                       │
  └──────────────────────────────────────────────────────┘
               │
               ▼
  5:00 PM — INDEX PUBLISHED (if approved)
```

---

## 🔌 API Design — REST Endpoints

```
  Our API follows REST conventions:

  ┌──────────────────────────────────────────────────────────────┐
  │  ENDPOINT                  │ METHOD │ WHAT IT DOES            │
  ├────────────────────────────┼────────┼─────────────────────────┤
  │                            │        │                         │
  │  /api/v1/health            │ GET    │ Check if server is up   │
  │                            │        │                         │
  │  /api/v1/prices/ingest     │ POST   │ Upload prices CSV       │
  │  /api/v1/prices/           │ GET    │ Get prices for a date   │
  │                            │        │                         │
  │  /api/v1/indices/calculate │ POST   │ Calculate index level   │
  │  /api/v1/indices/levels    │ GET    │ Get all index levels    │
  │  /api/v1/indices/latest    │ GET    │ Get latest level only   │
  │                            │        │                         │
  │  /api/v1/validation/run    │ POST   │ Run 7 validation rules  │
  │  /api/v1/validation/latest │ GET    │ Get latest results      │
  │                            │        │                         │
  │  /api/v1/incidents/        │ POST   │ Create new incident     │
  │  /api/v1/incidents/        │ GET    │ List all incidents      │
  │  /api/v1/incidents/{id}    │ PUT    │ Update an incident      │
  │                            │        │                         │
  │  /api/v1/publish/evaluate  │ POST   │ Run publish gate        │
  │                            │        │                         │
  │  /api/v1/constituents/     │ GET    │ List active constituents│
  │  /api/v1/rebalance/apply   │ POST   │ Apply a rebalance       │
  │                            │        │                         │
  └────────────────────────────┴────────┴─────────────────────────┘

  VERSIONING (api/v1):
  If we need breaking changes, we create /api/v2
  while v1 continues to work (backward compatible).
```

---

## 🔒 Data Flow Diagram — Following a Price

Let's trace ONE price from CSV file to published index:

```
  ┌───────────────────────────────────────────────────────────────┐
  │ STEP 1: CSV file arrives                                     │
  │                                                               │
  │  prices.csv:                                                  │
  │  date,ticker,close                                           │
  │  2026-04-01,AAPL,204.00  ← this price                       │
  │  2026-04-01,MSFT,396.00                                      │
  │  ...                                                          │
  └───────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
  ┌───────────────────────────────────────────────────────────────┐
  │ STEP 2: Ingestion Service                                    │
  │                                                               │
  │  1. Parse CSV row: AAPL, $204.00, 2026-04-01                 │
  │  2. Save to raw_prices table (unmodified)                     │
  │  3. Check: Is AAPL an active constituent? → Yes!              │
  │  4. Save to prices table (cleaned)                            │
  └───────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
  ┌───────────────────────────────────────────────────────────────┐
  │ STEP 3: Calculation Service                                  │
  │                                                               │
  │  1. Get AAPL's previous price: $200.00 (from yesterday)      │
  │  2. Calculate return: ($204 - $200) / $200 = +2.00%          │
  │  3. Apply weight: +2.00% × (1/17) = +0.1176%                │
  │  4. Add to portfolio return sum                               │
  │  5. After all 17 stocks: portfolio return = +1.065%           │
  │  6. New level: 1000 × 1.01065 = 1010.65                      │
  │  7. Save to index_levels with status=CANDIDATE                │
  └───────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
  ┌───────────────────────────────────────────────────────────────┐
  │ STEP 4: Validation Service                                   │
  │                                                               │
  │  Check all 7 rules...                                         │
  │  All PASS! ✅                                                 │
  └───────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
  ┌───────────────────────────────────────────────────────────────┐
  │ STEP 5: Publish Gate                                         │
  │                                                               │
  │  Decision: APPROVED                                           │
  │  Status changed: CANDIDATE → FINAL                            │
  │  Index level 1010.65 is now OFFICIAL!                         │
  └───────────────────────────────────────────────────────────────┘
```

---

## 🐳 Docker — Running Everything Together

```
  Docker packages our entire system into containers:

  ┌────────────────────────────────────────────────────────┐
  │  docker-compose.yml defines 3 containers:              │
  │                                                        │
  │  ┌────────────────────────────────────────────────┐   │
  │  │  Container: backend                             │   │
  │  │  Image: Python 3.12 + FastAPI                   │   │
  │  │  Port: 8000                                     │   │
  │  │  Command: uvicorn app.main:app                  │   │
  │  └────────────────────────────────────────────────┘   │
  │                                                        │
  │  ┌────────────────────────────────────────────────┐   │
  │  │  Container: database                            │   │
  │  │  Image: PostgreSQL 16                           │   │
  │  │  Port: 5432                                     │   │
  │  │  Volume: postgres_data (persists between runs)  │   │
  │  └────────────────────────────────────────────────┘   │
  │                                                        │
  │  ┌────────────────────────────────────────────────┐   │
  │  │  Container: frontend                            │   │
  │  │  Image: Node.js 20 + Vite                       │   │
  │  │  Port: 3000                                     │   │
  │  │  Command: npm run dev                           │   │
  │  └────────────────────────────────────────────────┘   │
  │                                                        │
  │  Start everything with ONE command:                    │
  │  $ docker-compose up -d                                │
  │                                                        │
  └────────────────────────────────────────────────────────┘

  WHY DOCKER?
  ┌──────────────────────────────────────────────────────┐
  │  ✅ "Works on my machine" → works EVERYWHERE        │
  │  ✅ Easy setup: one command starts everything        │
  │  ✅ Isolated: won't conflict with other software    │
  │  ✅ Reproducible: same setup every time             │
  └──────────────────────────────────────────────────────┘
```

---

## 🔧 Design Decisions — Why We Chose What We Chose

### Decision 1: Monolith vs Microservices
```
  ┌──────────────────────────────────────────────────────────┐
  │  WE CHOSE: Monolith (one FastAPI app)                    │
  │                                                          │
  │  WHY NOT microservices?                                  │
  │                                                          │
  │  Microservices = Separate services for:                  │
  │  - Ingestion service (own container)                     │
  │  - Calculation service (own container)                   │
  │  - Validation service (own container)                    │
  │  - Each with own database                                │
  │                                                          │
  │  For 17 stocks: That's WAY overkill! 🔨                 │
  │                                                          │
  │  Monolith benefits for us:                               │
  │  ✅ Simple deployment                                    │
  │  ✅ Shared database (no data sync issues)               │
  │  ✅ Easy debugging (everything in one process)          │
  │  ✅ One codebase to understand                          │
  │                                                          │
  │  Rule: Start with monolith, split later IF needed.      │
  └──────────────────────────────────────────────────────────┘
```

### Decision 2: Async Architecture
```
  ┌──────────────────────────────────────────────────────┐
  │  WE CHOSE: Async FastAPI + asyncpg                   │
  │                                                      │
  │  WHY?                                                │
  │  Our app is I/O-bound (waiting for database a lot)   │
  │  Async allows handling many requests simultaneously  │
  │                                                      │
  │  Sync:  Request → wait for DB ─── → respond         │
  │  Async: Request → query DB → handle another request │
  │                   → DB done → continue → respond    │
  │                                                      │
  │  Result: Higher throughput, better resource usage    │
  └──────────────────────────────────────────────────────┘
```

### Decision 3: Decimal for All Money Calculations
```
  ┌──────────────────────────────────────────────────────┐
  │  WE CHOSE: Python Decimal, not float                 │
  │                                                      │
  │  WHY?                                                │
  │  float: 0.1 + 0.2 = 0.30000000000000004             │
  │  Decimal: 0.1 + 0.2 = 0.3                           │
  │                                                      │
  │  For financial calculations, tiny rounding errors    │
  │  COMPOUND over time and become significant.          │
  │                                                      │
  │  Example over 250 trading days:                      │
  │  Float error: could be ±$5,000 on a $1B index       │
  │  Decimal: exact to 6 decimal places ✅               │
  └──────────────────────────────────────────────────────┘
```

---

## 📈 Scaling Considerations — What If We Grew?

```
  Currently: 1 index, 17 stocks, 1 calculation per day
  
  If we needed to scale:

  ┌──────────────────────────────────────────────────────────┐
  │                                                          │
  │  SCENARIO 1: 100 indices, 5000 stocks                    │
  │  ─────────────────────────────────────                   │
  │  → Add connection pooling (pgBouncer)                    │
  │  → Parallel calculations per index                       │
  │  → Consider splitting to microservices                   │
  │  → Add Redis for caching common queries                  │
  │                                                          │
  │  SCENARIO 2: Real-time calculations (every 15 seconds)   │
  │  ────────────────────────────────────────────             │
  │  → Switch to streaming data (Kafka, not CSV)             │
  │  → In-memory calculation engine                          │
  │  → Pre-compute and cache repeated queries                │
  │  → Separate read/write databases (CQRS)                  │
  │                                                          │
  │  SCENARIO 3: Multi-region (US, EU, APAC)                 │
  │  ──────────────────────────────────────                   │
  │  → Database replication across regions                    │
  │  → CDN for static assets (frontend)                      │
  │  → Region-aware API routing                              │
  │                                                          │
  └──────────────────────────────────────────────────────────┘
```

---

## 📊 Monitoring & Observability

```
  In production, we'd monitor:

  ┌──────────────────────────────────────────────────────────┐
  │                                                          │
  │  APPLICATION METRICS:                                    │
  │  ├── API response times (P50, P95, P99)                 │
  │  ├── Error rates by endpoint                             │
  │  ├── Calculation duration                                │
  │  └── Queue depths (pending calculations)                 │
  │                                                          │
  │  BUSINESS METRICS:                                       │
  │  ├── Publication success rate (daily)                    │
  │  ├── MTTD and MTTR trends                               │
  │  ├── Validation pass rate                                │
  │  └── Incident count by severity                          │
  │                                                          │
  │  INFRASTRUCTURE METRICS:                                 │
  │  ├── CPU and memory usage                                │
  │  ├── Database connection pool utilization                │
  │  ├── Disk space remaining                                │
  │  └── Container health checks                             │
  │                                                          │
  │  ALERTING:                                               │
  │  ├── P1: PagerDuty → phone call immediately             │
  │  ├── P2: Slack #alerts → respond within 30 min          │
  │  ├── P3: Email → next business day                      │
  │  └── P4: Dashboard notification only                     │
  │                                                          │
  └──────────────────────────────────────────────────────────┘
```

---

## 🧪 CI/CD Pipeline

```
  Every code change goes through:

  ┌─────────┐    ┌───────────┐    ┌──────────┐    ┌──────────┐
  │  PUSH   │───►│   BUILD   │───►│  TEST    │───►│  DEPLOY  │
  │  code   │    │  Docker   │    │  pytest  │    │  staging │
  └─────────┘    │  images   │    │  linting │    │  → prod  │
                 └───────────┘    │  coverage│    └──────────┘
                                  └──────────┘

  GitHub Actions runs:
  1. Lint code (ruff)
  2. Type check (mypy)
  3. Run all tests (pytest)
  4. Check coverage (>80%)
  5. Build Docker images
  6. Deploy to staging
  
  If ANY step fails → deployment STOPS.
  We never ship broken code! ✅
```

---

## ❓ Interview Practice Questions

1. **"Walk me through the system architecture."**
   > *Answer: Three-tier architecture: React frontend (dashboard), FastAPI backend (API + business logic + scheduler), PostgreSQL database. All containerized with Docker Compose. Daily pipeline: ingest CSV data → calculate index levels → validate with 7 rules → publish if approved. Incidents auto-created on validation failure.*

2. **"Why FastAPI + React + PostgreSQL?"**
   > *Answer: FastAPI: async Python (good for DB-heavy I/O work), auto-generated API docs, type safety with Pydantic. React: component-based UI, rich ecosystem for charts (Recharts), TypeScript for safety. PostgreSQL: robust, ACID-compliant, excellent async support with asyncpg, production-ready.*

3. **"How would you scale this system to 1000 indices?"**
   > *Answer: Start by profiling bottlenecks. Likely database reads are the bottleneck. Add connection pooling, parallelize index calculations, add Redis caching for frequently-accessed data. If needed, split into microservices: ingestion service, calculation service, validation service. Use message queues (RabbitMQ/Kafka) for async processing.*

4. **"How do you ensure data consistency?"**
   > *Answer: Database transactions ensure atomicity. Unique constraints prevent duplicate prices. Validation runs before publishing (never publish directly). Audit logs track all changes. CANDIDATE → FINAL status transition is the final gate.*

---

← [10 — Testing Strategy](./10_testing_strategy.md) | **Back to Start:** [00 — Domain Glossary](./00_domain_glossary.md) →
