# 🐍 FastAPI Backend — How Our Server Works

> **Goal:** Understand the backend architecture, key patterns, and how all the pieces fit together — even if you've never built an API before.

---

## 📚 What Is a Backend / API?

```
  Think of a restaurant:

  ┌─────────────────────────────────────────────────────────┐
  │                                                         │
  │  YOU (customer)           WAITER           KITCHEN      │
  │  ┌──────────┐          ┌──────────┐      ┌──────────┐ │
  │  │ "I want  │──order──►│ Takes    │─────►│ Cooks    │ │
  │  │  pasta"  │          │ order to │      │ the food │ │
  │  │          │◄──food───│ kitchen  │◄─────│          │ │
  │  └──────────┘          └──────────┘      └──────────┘ │
  │                                                         │
  │  In software:                                           │
  │                                                         │
  │  FRONTEND              API (FastAPI)      DATABASE      │
  │  (React app)           (our backend)      (PostgreSQL)  │
  │  ┌──────────┐          ┌──────────┐      ┌──────────┐ │
  │  │ "Show me │──HTTP───►│ Process  │─────►│ Get data │ │
  │  │  prices" │ request  │ request  │ SQL  │ from     │ │
  │  │          │◄──JSON───│          │◄─────│ tables   │ │
  │  └──────────┘ response └──────────┘      └──────────┘ │
  │                                                         │
  └─────────────────────────────────────────────────────────┘
```

---

## 🏗️ Our Project Structure — The File Map

```
  backend/
  │
  ├── app/                        ← Main application code
  │   ├── __init__.py             
  │   ├── main.py                 ← 🚀 App entry point (starts the server)
  │   ├── config.py               ← ⚙️ Settings (database URL, ports, etc.)
  │   ├── dependencies.py         ← 🔌 Shared dependencies
  │   │
  │   ├── api/v1/                 ← 🛤️ ROUTES (URL endpoints)
  │   │   ├── health.py           │    GET  /health
  │   │   ├── prices.py           │    POST /prices/ingest
  │   │   ├── indices.py          │    POST /indices/calculate
  │   │   ├── constituents.py     │    GET  /constituents/
  │   │   ├── validation.py       │    POST /validation/run
  │   │   ├── incidents.py        │    POST /incidents/
  │   │   └── publish.py          │    POST /publish/evaluate
  │   │
  │   ├── models/                 ← 📦 DATABASE MODELS (table definitions)
  │   │   ├── constituent.py      │    constituents table
  │   │   ├── price.py            │    prices + raw_prices tables
  │   │   ├── index_level.py      │    index_levels table
  │   │   ├── validation_result.py│    validation_results table
  │   │   ├── incident.py         │    incidents table
  │   │   ├── audit_log.py        │    audit_logs table
  │   │   └── rebalance.py        │    fx_rates, dividends, etc.
  │   │
  │   ├── schemas/                ← 📋 SCHEMAS (request/response shapes)
  │   │   ├── price.py            │    PriceResponse, PriceIngestResponse
  │   │   ├── index.py            │    IndexLevelResponse, CalcRequest
  │   │   ├── incident.py         │    IncidentCreate, IncidentResponse
  │   │   └── validation.py       │    ValidationRunResponse
  │   │
  │   ├── services/               ← 🧠 SERVICES (business logic)
  │   │   ├── calculation_service.py │  Index calculation math
  │   │   ├── validation_service.py  │  7 validation rules
  │   │   ├── ingestion_service.py   │  CSV file processing  
  │   │   ├── incident_service.py    │  Create/update incidents
  │   │   ├── publish_service.py     │  Publish gate logic
  │   │   └── rebalance_service.py   │  Apply rebalances
  │   │
  │   ├── database/               ← 🗄️ DATABASE CONNECTION
  │   │   └── connection.py       │    Async engine + session
  │   │
  │   ├── tasks/                  ← ⏰ SCHEDULED JOBS
  │   │   └── scheduler.py        │    Daily calculate→validate→publish
  │   │
  │   └── utils/                  ← 🔧 UTILITIES
  │       ├── logger.py           │    Structured logging
  │       ├── constants.py        │    Thresholds, status values
  │       └── decimal_utils.py    │    Financial math helpers
  │
  ├── alembic/                    ← 📊 Database migrations
  ├── tests/                      ← 🧪 Test suite
  └── pyproject.toml              ← 📦 Dependencies (Poetry)
```

---

## 🧩 Key Pattern: The 3-Layer Architecture

```
  Every request flows through 3 layers:

  ┌────────────────────────────────────────────────────────────────┐
  │                                                                │
  │  Layer 1: ROUTE (api/v1/*.py)                                  │
  │  ═══════════════════════════                                   │
  │  Job: Receive HTTP request, validate input, return response    │
  │  Think: The WAITER — takes the order, brings the food         │
  │  Code: Very thin! Just calls the service.                      │
  │                                                                │
  │  ┌──────────────────────────────────────────────────────┐     │
  │  │ @router.post("/indices/calculate")                    │     │
  │  │ async def calculate(request, db):                     │     │
  │  │     result = await calculation_service(db, date)      │     │
  │  │     return result     # ← That's it! Very simple.    │     │
  │  └──────────────────────────────────────────────────────┘     │
  │         │                                                      │
  │         ▼                                                      │
  │  Layer 2: SERVICE (services/*.py)                              │
  │  ═══════════════════════════════                               │
  │  Job: Business logic — the actual work                         │
  │  Think: The CHEF — actually cooks the food                    │
  │  Code: Most of the logic lives here.                           │
  │                                                                │
  │  ┌──────────────────────────────────────────────────────┐     │
  │  │ async def calculate_index_level(db, date):            │     │
  │  │     constituents = await get_constituents(db)         │     │
  │  │     prices = await get_prices(db, date)               │     │
  │  │     # ... complex calculation logic ...               │     │
  │  │     return new_index_level                            │     │
  │  └──────────────────────────────────────────────────────┘     │
  │         │                                                      │
  │         ▼                                                      │
  │  Layer 3: DATABASE (models/*.py + database/connection.py)      │
  │  ═══════════════════════════════════════════════════════       │
  │  Job: Store and retrieve data                                  │
  │  Think: The PANTRY — stores all the ingredients               │
  │  Code: SQLAlchemy ORM queries.                                 │
  │                                                                │
  │  ┌──────────────────────────────────────────────────────┐     │
  │  │ result = await db.execute(                            │     │
  │  │     select(Price).where(Price.ticker == "AAPL")       │     │
  │  │ )                                                     │     │
  │  │ price = result.scalar_one_or_none()                   │     │
  │  └──────────────────────────────────────────────────────┘     │
  │                                                                │
  └────────────────────────────────────────────────────────────────┘
```

**Why 3 layers?**
```
  ┌────────────────────────────────────────────┐
  │  Without layers:                           │
  │  Everything in one file = spaghetti code   │
  │  Hard to test, hard to change, hard to     │
  │  read, hard to maintain. 🍝                │
  │                                            │
  │  With layers:                              │
  │  Each part has ONE job                     │
  │  Route = HTTP stuff                        │
  │  Service = Business logic                  │
  │  Database = Data storage                   │
  │                                            │
  │  Want to change how calculation works?     │
  │  → Edit ONLY the service                   │
  │  Route and database stay the same!         │
  └────────────────────────────────────────────┘
```

---

## 🔧 Key Concept: Dependency Injection

Don't worry — it sounds scarier than it is!

```
  "Dependency Injection" means:
  "Instead of creating things yourself, ask for them to be given to you"

  ┌────────────────────────────────────────────────────────────┐
  │                                                            │
  │  WITHOUT dependency injection:                             │
  │  ┌──────────────────────────────────────────┐             │
  │  │ @router.get("/prices/")                   │             │
  │  │ async def get_prices():                   │             │
  │  │     db = create_database_connection()     │ ← You      │
  │  │     try:                                  │   create    │
  │  │         result = await db.execute(...)    │   the DB    │
  │  │     finally:                              │   yourself  │
  │  │         await db.close()                  │   every     │
  │  │     return result                         │   time!     │
  │  └──────────────────────────────────────────┘             │
  │                                                            │
  │  WITH dependency injection (how we do it):                 │
  │  ┌──────────────────────────────────────────┐             │
  │  │ @router.get("/prices/")                   │             │
  │  │ async def get_prices(                     │             │
  │  │     db: AsyncSession = Depends(get_db)    │ ← FastAPI   │
  │  │ ):                                        │   gives     │
  │  │     result = await db.execute(...)        │   you the   │
  │  │     return result                         │   DB session│
  │  └──────────────────────────────────────────┘   automati-  │
  │                                                  cally!    │
  └────────────────────────────────────────────────────────────┘

  Think of it like:
  ❌ "I'll build my own oven to cook this meal"
  ✅ "Please give me an oven" (someone else sets it up)
```

The `get_db` function:
```python
async def get_db():
    """Give me a database session, and clean up when done."""
    async with AsyncSessionLocal() as session:
        try:
            yield session            # ← Give the session to the route
            await session.commit()   # ← Save changes if all went well
        except Exception:
            await session.rollback() # ← Undo changes if something failed
            raise
```

---

## ⚡ What Is Async? (async/await)

```
  Imagine a coffee shop with ONE barista:

  SYNCHRONOUS (blocking):
  ┌──────────────────────────────────────────────┐
  │  Customer 1 orders coffee                     │
  │  Barista: starts making coffee... ⏳          │
  │  Customer 2 arrives: "Please wait" 🚫         │
  │  Customer 3 arrives: "Please wait" 🚫         │
  │  ... 3 minutes later ...                      │
  │  Barista: "Here's customer 1's coffee" ☕     │
  │  Barista: NOW starts customer 2's order       │
  │                                               │
  │  Everyone waits in line. Slow! 🐢              │
  └──────────────────────────────────────────────┘

  ASYNCHRONOUS (non-blocking):
  ┌──────────────────────────────────────────────┐
  │  Customer 1 orders coffee                     │
  │  Barista: starts brewing... ☕ (takes 3 min)  │
  │  While waiting: "Customer 2, what'll you have?"│
  │  Customer 2 orders tea                        │
  │  Barista: puts water on... 🫖 (takes 2 min)   │
  │  While waiting: "Customer 3, what'll you have?"│
  │  Customer 3 orders juice                      │
  │  ... 3 minutes total ...                      │
  │  All 3 orders done TOGETHER! 🚀               │
  └──────────────────────────────────────────────┘

  In code:
  async def get_prices(db):       ← "I might need to wait"
      result = await db.execute() ← "Go do this, I'll wait here"
      return result               ← "Thanks, now I'll continue"

  "await" = "go do this slow thing (database query, API call, etc.)
             and come back when done. Meanwhile, handle other requests."
```

---

## 🔑 Configuration with Pydantic Settings

```
  ┌──────────────────────────────────────────────────────┐
  │  Instead of hardcoding values:                       │
  │                                                      │
  │  ❌ DATABASE_URL = "postgresql://user:pass@host/db"  │
  │     (Everyone sees your password! Bad for security!) │
  │                                                      │
  │  We use environment variables:                       │
  │                                                      │
  │  .env file (NOT in git):                             │
  │  ┌──────────────────────────────────────────┐        │
  │  │ DATABASE_URL=postgresql+asyncpg://...     │        │
  │  │ DEBUG=true                                │        │
  │  │ LOG_LEVEL=INFO                            │        │
  │  └──────────────────────────────────────────┘        │
  │                                                      │
  │  config.py:                                          │
  │  ┌──────────────────────────────────────────┐        │
  │  │ class Settings(BaseSettings):            │        │
  │  │     DATABASE_URL: str                    │        │
  │  │     DEBUG: bool = False                  │        │
  │  │     LOG_LEVEL: str = "INFO"              │        │
  │  │                                          │        │
  │  │     # Automatically reads from .env!     │        │
  │  └──────────────────────────────────────────┘        │
  │                                                      │
  │  Different settings per environment:                 │
  │  Development: DEBUG=true, LOG_LEVEL=DEBUG             │
  │  Production:  DEBUG=false, LOG_LEVEL=WARNING          │
  └──────────────────────────────────────────────────────┘
```

---

## 📮 How a Request Flows (Complete Example)

Let's trace what happens when you click "Calculate Index" on the dashboard:

```
  ┌──────────────────────────────────────────────────────────────┐
  │                                                              │
  │  1️⃣ Frontend sends HTTP request                              │
  │     POST http://localhost:8000/api/v1/indices/calculate       │
  │     Body: { "date": "2026-04-01", "index_name": "INDEXOPS" } │
  │                                                              │
  │  2️⃣ FastAPI receives it                                      │
  │     main.py → api/v1/__init__.py → indices.py                │
  │     Route matched: @router.post("/indices/calculate")        │
  │                                                              │
  │  3️⃣ Input validated (Pydantic schema)                        │
  │     Is "date" a valid date? ✅                                │
  │     Is "index_name" a string? ✅                              │
  │                                                              │
  │  4️⃣ Database session injected                                │
  │     db: AsyncSession = Depends(get_db)                       │
  │     Fresh database connection ready ✅                        │
  │                                                              │
  │  5️⃣ Service called                                           │
  │     result = await calculation_service.                       │
  │         calculate_index_level(db, "2026-04-01")              │
  │                                                              │
  │  6️⃣ Service does the work                                    │
  │     - Gets 17 active constituents from DB                    │
  │     - Gets today's and yesterday's prices from DB            │
  │     - Converts FX for SHEL and SAP                           │
  │     - Calculates returns for each stock                      │
  │     - Calculates portfolio return                            │
  │     - Computes new PR and NTR levels                         │
  │     - Saves as CANDIDATE in index_levels table               │
  │                                                              │
  │  7️⃣ Response returned                                        │
  │     { "message": "Index calculated", "level_pr": 1010.65 }  │
  │     HTTP 200 OK                                              │
  │                                                              │
  │  8️⃣ Frontend receives response                               │
  │     Dashboard updates with new index level! 📊               │
  │                                                              │
  └──────────────────────────────────────────────────────────────┘
```

---

## 📝 FastAPI Auto-Generated Docs

One of FastAPI's best features — free API documentation!

```
  Visit: http://localhost:8000/docs

  ┌──────────────────────────────────────────────────────────┐
  │  🌐 Swagger UI — Interactive API Documentation           │
  │  ──────────────────────────────────────────────          │
  │                                                          │
  │  GET  /api/v1/health          ► Health Check             │
  │  POST /api/v1/prices/ingest   ► Upload Prices CSV        │
  │  GET  /api/v1/prices/         ► Get Prices               │
  │  POST /api/v1/indices/calculate ► Calculate Index         │
  │  GET  /api/v1/indices/levels  ► Get Index Levels          │
  │  ...                                                      │
  │                                                          │
  │  You can TEST endpoints right in the browser!            │
  │  Click "Try it out" → fill in params → click "Execute"  │
  │  See the response instantly.                             │
  └──────────────────────────────────────────────────────────┘

  This is auto-generated from our code — no writing needed!
  FastAPI reads our type hints and Pydantic schemas to 
  create this UI automatically.
```

---

## ❓ Interview Practice Questions

1. **"Why did you choose FastAPI over Flask/Django?"**
   > *FastAPI: native async support (great for DB-heavy ops), automatic API docs (Swagger UI), built-in request validation with Pydantic, type hints everywhere (catches bugs early), very fast performance. Flask is simpler but synchronous. Django is heavier with features we don't need (admin panel, ORM — we use SQLAlchemy).*

2. **"Explain how dependency injection works in your project."**
   > *Routes declare what they need using Depends(). For database access, we use Depends(get_db) which provides an AsyncSession. FastAPI creates the session before the request, we use it during the request, and it auto-commits or rolls back when done. This means routes don't manage their own connections — clean and testable.*

3. **"What's the service layer pattern and why use it?"**
   > *Routes are thin controllers — they only handle HTTP (parse request, return response). Business logic lives in services. This separation makes services testable without HTTP, reusable across multiple routes, and easier to understand. If I need to change how calculation works, I edit ONE file (calculation_service.py) and all routes using it get the update.*

---

← [06 — FX Handling](./06_fx_handling.md) | **Next:** [08 — React Frontend](./08_react_frontend.md) →
