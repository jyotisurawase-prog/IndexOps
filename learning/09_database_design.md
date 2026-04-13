# 🗄️ Database Design — How We Store Everything

> **Goal:** Understand the database tables, relationships, and patterns used in our IndexOps system — even if you've never designed a database before.

---

## 📚 What Is a Database?

```
  Think of a database as a FILING CABINET:

  ┌─────────────────────────────────────────────────────────┐
  │                                                         │
  │  📁 Drawer 1: "Constituents" (what stocks are in index)│
  │  📁 Drawer 2: "Prices" (daily stock prices)            │
  │  📁 Drawer 3: "Index Levels" (calculated results)      │
  │  📁 Drawer 4: "Incidents" (things that went wrong)     │
  │  📁 Drawer 5: "Audit Logs" (who changed what)         │
  │  📁 Drawer 6: "FX Rates" (currency exchange rates)    │
  │  📁 Drawer 7: "Dividends" (dividend payments)         │
  │                                                         │
  │  Each "drawer" is a TABLE                               │
  │  Each "folder" in the drawer is a ROW                   │
  │  Each "label" on the folder is a COLUMN                 │
  │                                                         │
  └─────────────────────────────────────────────────────────┘
```

---

## 🏗️ Our Tables — The Big Picture

```
  ┌──────────────────────┐
  │   CONSTITUENTS       │──────────────┐
  │   (stocks in index)  │              │
  └──────────┬───────────┘              │
             │                          │
             │ ticker                   │ ticker
             │                          │
  ┌──────────▼───────────┐   ┌──────────▼───────────┐
  │   PRICES             │   │   DIVIDENDS           │
  │   (daily prices)     │   │   (dividend payments)  │
  └──────────┬───────────┘   └──────────────────────┘
             │
             │ used in calculation
             │
  ┌──────────▼───────────┐   ┌──────────────────────┐
  │   INDEX_LEVELS       │──►│  VALIDATION_RESULTS   │
  │   (calculated index) │   │  (7 rule checks)      │
  └──────────┬───────────┘   └──────────────────────┘
             │
             │ if validation fails
             │
  ┌──────────▼───────────┐   ┌──────────────────────┐
  │   INCIDENTS          │──►│  AUDIT_LOGS           │
  │   (problems)         │   │  (change history)     │
  └──────────────────────┘   └──────────────────────┘

  ┌──────────────────────┐
  │   FX_RATES           │  (standalone — used during calculation)
  │   (currency rates)   │
  └──────────────────────┘
```

---

## 📋 Table 1: CONSTITUENTS — The Index Basket

```
  This table stores WHAT stocks are in our index:

  ┌──────┬─────────────────────┬──────────┬────────┬────────┬──────────┐
  │ id   │ name                │ ticker   │currency│ shares │ active   │
  ├──────┼─────────────────────┼──────────┼────────┼────────┼──────────┤
  │ 1    │ Apple Inc           │ AAPL     │ USD    │ 1,000  │ true  ✅ │
  │ 2    │ Microsoft Corp      │ MSFT     │ USD    │ 1,000  │ true  ✅ │
  │ 3    │ Alphabet Inc        │ GOOGL    │ USD    │ 1,000  │ true  ✅ │
  │ ...  │ ...                 │ ...      │ ...    │ ...    │ ...      │
  │ 16   │ Shell PLC           │ SHEL     │ GBP    │ 1,000  │ true  ✅ │
  │ 17   │ SAP SE              │ SAP      │ EUR    │ 1,000  │ true  ✅ │
  │ 18   │ Bank of America     │ BAC      │ USD    │ 1,000  │ false ❌ │ ← removed!
  └──────┴─────────────────────┴──────────┴────────┴────────┴──────────┘
  
  Key columns:
  • ticker:   How we identify the stock (matches CSV data)
  • currency: What currency the stock trades in
  • shares:   Number of shares in the index basket
  • active:   Is it currently in the index? (false if removed)
  
  SQLAlchemy model:
  ┌───────────────────────────────────────────────┐
  │ class Constituent(Base):                      │
  │     __tablename__ = "constituents"            │
  │     id = Column(Integer, primary_key=True)    │
  │     ticker = Column(String, unique=True)      │
  │     name = Column(String)                     │
  │     currency = Column(String, default="USD")  │
  │     shares = Column(Integer, default=1000)    │
  │     active = Column(Boolean, default=True)    │
  │     added_date = Column(Date)                 │
  │     removed_date = Column(Date, nullable=True)│
  └───────────────────────────────────────────────┘
```

---

## 📋 Table 2: PRICES — Daily Stock Prices

```
  ┌──────┬────────┬────────────┬──────────┬──────────────┐
  │ id   │ ticker │ date       │ close    │ source       │
  ├──────┼────────┼────────────┼──────────┼──────────────┤
  │ 1    │ AAPL   │ 2026-04-01 │ 204.00   │ vendor_a     │
  │ 2    │ AAPL   │ 2026-04-02 │ 206.50   │ vendor_a     │
  │ 3    │ MSFT   │ 2026-04-01 │ 396.00   │ vendor_a     │
  │ 4    │ MSFT   │ 2026-04-02 │ 401.20   │ vendor_a     │
  │ ...  │        │            │          │              │
  └──────┴────────┴────────────┴──────────┴──────────────┘
  
  IMPORTANT: One row per stock per day!
  
  The COMBINATION of (ticker + date) must be unique:
  ✅ AAPL + 2026-04-01
  ✅ AAPL + 2026-04-02
  ❌ AAPL + 2026-04-01 (duplicate — rejected!)
  
  We also keep RAW prices (before cleaning):
  ┌──────┬────────┬────────────┬──────────┬────────────────┐
  │ id   │ ticker │ date       │ close    │ validation_note│
  ├──────┼────────┼────────────┼──────────┼────────────────┤
  │ 1    │ AAPL   │ 2026-04-01 │ 204.00   │ OK             │
  │ 2    │ XXYZ   │ 2026-04-01 │ 99.00    │ NOT_CONSTITUENT│ ← Unknown ticker
  └──────┴────────┴────────────┴──────────┴────────────────┘
  
  raw_prices keeps EVERYTHING from the CSV — even invalid data.
  We use it for troubleshooting: "Was AMZN in the CSV at all?"
```

---

## 📋 Table 3: INDEX_LEVELS — Calculated Results

```
  ┌──────┬────────────┬──────────┬──────────┬────────────┬──────────┐
  │ id   │ date       │ level_pr │ level_ntr│ status     │return_pct│
  ├──────┼────────────┼──────────┼──────────┼────────────┼──────────┤
  │ 1    │ 2026-04-01 │ 1010.65  │ 1011.00  │ FINAL   ✅ │ +1.065%  │
  │ 2    │ 2026-04-02 │ 1018.23  │ 1018.80  │ FINAL   ✅ │ +0.750%  │
  │ 3    │ 2026-04-03 │ 1005.12  │ 1005.65  │ CANDIDATE⏳│ -1.286%  │
  └──────┴────────────┴──────────┴──────────┴────────────┴──────────┘
  
  Status lifecycle:
  
  CANDIDATE ──► (validation runs) ──►  FINAL      (if all pass)
                                  ──►  CANDIDATE  (if blocked, stays)
  
  ╔══════════════════════════════════════════════════════════╗
  ║  A CANDIDATE level is never published to clients!       ║
  ║  Only FINAL levels are the "official" published index.  ║
  ╚══════════════════════════════════════════════════════════╝
```

---

## 📋 Table 4: VALIDATION_RESULTS

```
  ┌──────┬────────────┬─────────────────────┬────────┬──────────────────────────┐
  │ id   │ date       │ rule_name           │ status │ message                  │
  ├──────┼────────────┼─────────────────────┼────────┼──────────────────────────┤
  │ 1    │ 2026-04-01 │ MISSING_PRICE       │ PASS   │ All 17 prices found      │
  │ 2    │ 2026-04-01 │ STALE_PRICE         │ PASS   │ All prices current       │
  │ 3    │ 2026-04-01 │ LARGE_DEVIATION     │ WARN   │ Daily return +5.2%       │
  │ 4    │ 2026-04-01 │ CONSTITUENT_COUNT   │ PASS   │ 17 active (expected 17)  │
  │ 5    │ 2026-04-01 │ DUPLICATE_DIVIDEND  │ PASS   │ No duplicates            │
  │ 6    │ 2026-04-01 │ STALE_FX            │ PASS   │ FX rates current         │
  │ 7    │ 2026-04-01 │ WEIGHT_DRIFT        │ PASS   │ Max drift 0.8%           │
  └──────┴────────────┴─────────────────────┴────────┴──────────────────────────┘
  
  7 rows per day — one for each validation rule.
  This creates a complete audit trail for every decision.
```

---

## 📋 Table 5: INCIDENTS

```
  ┌──────┬────────────┬──────────────────────────┬──────────┬───────────┐
  │ id   │ severity   │ title                    │ status   │ created   │
  ├──────┼────────────┼──────────────────────────┼──────────┼───────────┤
  │ 1    │ P2         │ Missing prices for AMZN  │ RESOLVED │ Apr 1     │
  │ 2    │ P3         │ Stale FX for GBP/USD     │ OPEN     │ Apr 2     │
  └──────┴────────────┴──────────────────────────┴──────────┴───────────┘
  
  Statuses: OPEN → INVESTIGATING → RESOLVED → CLOSED
```

---

## 📋 Table 6: AUDIT_LOGS — Who Did What?

```
  ┌──────┬───────────┬────────────┬────────────┬──────────┬──────────┐
  │ id   │ entity    │ entity_id  │ action     │ field    │ new_value│
  ├──────┼───────────┼────────────┼────────────┼──────────┼──────────┤
  │ 1    │ incident  │ 1          │ CREATE     │ —        │ —        │
  │ 2    │ incident  │ 1          │ UPDATE     │ status   │ RESOLVED │
  │ 3    │ price     │ —          │ INGEST     │ —        │ 17 rows  │
  │ 4    │ index     │ 1          │ CALCULATE  │ level_pr │ 1010.65  │
  └──────┴───────────┴────────────┴────────────┴──────────┴──────────┘
  
  WHY THIS MATTERS:
  ┌──────────────────────────────────────────────────────────┐
  │  Regulators can ask: "Who changed this incident?"        │
  │  Legal can ask: "When was this price updated?"           │
  │  Management can ask: "What happened at 4:35 PM?"         │
  │                                                          │
  │  With audit logs, we can answer ALL of these questions!  │
  └──────────────────────────────────────────────────────────┘
```

---

## 🔑 Key Database Concepts

### Primary Key — Every Row Has an ID

```
  ┌─────────────────────────────────────────────────────┐
  │  Every table has an "id" column that auto-increments│
  │                                                     │
  │  id = 1 → first row                                 │
  │  id = 2 → second row                                │
  │  id = 3 → third row                                 │
  │                                                     │
  │  No two rows can have the same id!                   │
  │  This is how we uniquely identify each record.       │
  └─────────────────────────────────────────────────────┘
```

### Unique Constraint — No Duplicates!

```
  prices table: (ticker + date) must be unique

  ✅ Insert: AAPL, 2026-04-01, $204.00  → SUCCESS
  ✅ Insert: AAPL, 2026-04-02, $206.50  → SUCCESS (different date)
  ❌ Insert: AAPL, 2026-04-01, $205.00  → ERROR! Already exists!
  
  This PREVENTS us from accidentally having two prices
  for the same stock on the same day.
```

### Indexes (Database Indexes, not Financial!)

```
  ⚠️ Don't confuse database indexes with financial indices!

  A database INDEX is like a book's table of contents:

  WITHOUT index:
    "Find AAPL's price for April 1"
    → Scan ALL rows... row 1... row 2... row 487... row 488... found!
    → Time: 500ms 🐢

  WITH index on (ticker, date):
    "Find AAPL's price for April 1"
    → Jump directly to the right row
    → Time: 2ms 🚀

  We create indexes on columns we search by frequently:
  - prices (ticker, date)      ← "Get AAPL's price for today"
  - constituents (ticker)      ← "Find AAPL's info"
  - incidents (status)         ← "Show all OPEN incidents"
```

---

## 🔄 SQLAlchemy — Talking to the Database in Python

Instead of writing raw SQL, we use SQLAlchemy objects:

```
  ┌────────────────────────────────────────────────────────────┐
  │                                                            │
  │  RAW SQL (what the database understands):                  │
  │  ┌──────────────────────────────────────────────────────┐ │
  │  │  SELECT * FROM prices                                │ │
  │  │  WHERE ticker = 'AAPL' AND date = '2026-04-01'       │ │
  │  └──────────────────────────────────────────────────────┘ │
  │                                                            │
  │  SQLALCHEMY (what we write in Python):                    │
  │  ┌──────────────────────────────────────────────────────┐ │
  │  │  result = await db.execute(                          │ │
  │  │      select(Price)                                   │ │
  │  │      .where(Price.ticker == "AAPL")                  │ │
  │  │      .where(Price.date == date(2026, 4, 1))          │ │
  │  │  )                                                   │ │
  │  │  price = result.scalar_one_or_none()                 │ │
  │  └──────────────────────────────────────────────────────┘ │
  │                                                            │
  │  WHY? Because:                                             │
  │  ✅ Python type checking catches errors early              │
  │  ✅ No SQL injection vulnerabilities (security!)           │
  │  ✅ Works with any database (PostgreSQL, SQLite, etc.)    │
  │  ✅ IDE auto-completion helps you write queries            │
  │                                                            │
  └────────────────────────────────────────────────────────────┘
```

### Async — Non-Blocking Database Calls

```
  Our system uses ASYNC SQLAlchemy (asyncpg):

  ┌──────────────────────────────────────────────────────┐
  │  SYNC (old way):                                     │
  │  Request 1 → Query DB............. → Respond         │
  │  Request 2 →                 wait... → Query → Done  │
  │                                                      │
  │  ASYNC (our way):                                    │
  │  Request 1 → Query DB → (while waiting) → Respond   │
  │  Request 2 → Query DB → (runs parallel)  → Respond  │
  │                                                      │
  │  Much more efficient with many concurrent requests!  │
  └──────────────────────────────────────────────────────┘
```

---

## 🔄 Migrations with Alembic — Changing Tables Safely

```
  When you need to add a new column or table:

  ┌──────────────────────────────────────────────────────────┐
  │                                                          │
  │  ❌ DON'T: Manually edit the database                    │
  │     "ALTER TABLE prices ADD COLUMN volume INTEGER"       │
  │     (No record of what changed! Risky!)                 │
  │                                                          │
  │  ✅ DO: Create a migration file with Alembic             │
  │     alembic revision --autogenerate -m "add volume"      │
  │     alembic upgrade head                                 │
  │                                                          │
  │  This creates a VERSION-CONTROLLED change:               │
  │                                                          │
  │  alembic/versions/                                       │
  │  ├── 001_initial.py          ← Original tables           │
  │  ├── 002_add_indices.py      ← Added database indexes    │
  │  └── 003_add_volume.py       ← Added volume column       │
  │                                                          │
  │  Like git for your database structure!                   │
  │  Can upgrade AND downgrade!                              │
  └──────────────────────────────────────────────────────────┘
```

---

## 🧪 Practice: Reading a Query

```
  Can you understand what this query does?

  result = await db.execute(
      select(Price)
      .where(Price.ticker == "AAPL")
      .where(Price.date >= date(2026, 4, 1))
      .where(Price.date <= date(2026, 4, 30))
      .order_by(Price.date)
  )
  prices = result.scalars().all()

  Answer:
  "Get ALL of AAPL's prices for April 2026,
   sorted by date (oldest first)"
```

---

## ❓ Interview Practice Questions

1. **"How did you design the database schema?"**
   > *Answer: Core tables follow the domain: constituents (what's in the index), prices (daily stock prices), index_levels (calculated results), with supporting tables for validation results, incidents, audit logs, FX rates, and dividends. Each table has a clear purpose. Unique constraints prevent data duplication (e.g., one price per stock per day).*

2. **"Why PostgreSQL and not SQLite?"**
   > *Answer: PostgreSQL handles concurrent connections (multiple API requests at once), has better support for async operations (asyncpg driver), supports JSONB for flexible data, and is production-ready. SQLite is great for development but not for production multi-user systems.*

3. **"How do you handle database migrations?"**
   > *Answer: Alembic manages schema changes as versioned Python files. Each change is tracked, reversible, and applied consistently across environments. Never modify the database manually — always through migrations.*

---

← [08 — React Frontend](./08_react_frontend.md) | **Next:** [10 — Testing Strategy](./10_testing_strategy.md) →
