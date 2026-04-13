# 🧪 Testing Strategy — Making Sure Everything Works

> **Goal:** Understand why we test, what we test, and how our testing approach works — with real examples from the project.

---

## 📚 Why Do We Test?

```
  Imagine you're a baker:

  ┌────────────────────────────────────────────────────────┐
  │                                                        │
  │  Would you send a cake to a wedding WITHOUT tasting it?│
  │                                                        │
  │  ❌ NO!                                                │
  │                                                        │
  │  You'd:                                                │
  │  1. Taste the batter (unit test)                       │
  │  2. Check the layers work together (integration test)  │
  │  3. Do a final taste of the complete cake (E2E test)   │
  │                                                        │
  │  Same with software:                                   │
  │  We test at EVERY level to make sure our index          │
  │  calculations are CORRECT before publishing.           │
  │                                                        │
  │  Remember: A wrong index level = REAL MONEY lost!      │
  └────────────────────────────────────────────────────────┘
```

---

## 🏔️ The Testing Pyramid

```
  How much of each type do we write?

                    /\
                   /  \
                  / E2E \         ← Few (slow, expensive)
                 / tests \          "Does the whole system work?"
                /──────────\
               /            \
              / Integration  \    ← Some (medium speed)
             /   tests        \     "Do pieces work together?"
            /──────────────────\
           /                    \
          /    UNIT TESTS        \   ← MANY (fast, cheap)
         /                        \    "Does each function work?"
        /──────────────────────────\

  Most tests should be UNIT tests.
  They're fast (run in milliseconds) and test ONE thing.
```

---

## 🔬 Unit Tests — Testing Individual Functions

### What Is a Unit Test?

```
  A unit test checks ONE specific function with known inputs
  and verifies the output is what you expect.

  ┌─────────────────────────────────────────────────────────┐
  │                                                         │
  │  Function:   calculate_return(200, 204)                 │
  │  Input:      previous_price=200, current_price=204      │
  │  Expected:   0.02 (2%)                                  │
  │  Actual:     0.02 ✅ TEST PASSES!                       │
  │                                                         │
  │  Function:   calculate_return(200, 190)                 │
  │  Input:      previous_price=200, current_price=190      │
  │  Expected:   -0.05 (-5%)                                │
  │  Actual:     -0.05 ✅ TEST PASSES!                      │
  │                                                         │
  │  Function:   calculate_return(0, 204)                   │
  │  Input:      previous_price=0, current_price=204        │
  │  Expected:   ERROR (can't divide by zero!)              │
  │  Actual:     ERROR ✅ TEST PASSES! (correctly caught)    │
  │                                                         │
  └─────────────────────────────────────────────────────────┘
```

### Real Example from Our Project

```python
# tests/test_calculation.py

def test_calculate_return():
    """Test basic return calculation."""
    # ARRANGE: Set up inputs
    previous_price = Decimal("200.00")
    current_price = Decimal("204.00")
    
    # ACT: Run the function
    result = calculate_return(previous_price, current_price)
    
    # ASSERT: Check the result
    assert result == Decimal("0.0200")  # +2%


def test_calculate_return_negative():
    """Test negative return."""
    previous = Decimal("200.00")
    current = Decimal("190.00")
    
    result = calculate_return(previous, current)
    
    assert result == Decimal("-0.0500")  # -5%


def test_calculate_return_zero_price():
    """Test that zero previous price raises error."""
    with pytest.raises(ValueError):
        calculate_return(Decimal("0"), Decimal("100"))
```

### The AAA Pattern (Arrange, Act, Assert)

```
  Every well-written test follows this pattern:

  ┌──────────────────────────────────────────────────┐
  │                                                  │
  │  ARRANGE:  Set up the test data                  │
  │            "Here are the inputs"                 │
  │                                                  │
  │  ACT:      Run the function being tested         │
  │            "Do the thing"                        │
  │                                                  │
  │  ASSERT:   Check the result is correct           │
  │            "Did it work as expected?"             │
  │                                                  │
  └──────────────────────────────────────────────────┘

  Easy to remember: "Given... When... Then..."
  
  Given these prices (ARRANGE),
  When I calculate the return (ACT),
  Then I expect +2% (ASSERT).
```

---

## 🧩 What We Test in IndexOps

### 1. Calculation Tests (MOST CRITICAL!)

```
  These are the most important tests in our entire system.
  If calculations are wrong, EVERYTHING is wrong.

  ┌──────────────────────────────────────────────────────────┐
  │  TEST: Calculate PR index level with 3 stocks            │
  │                                                          │
  │  Setup:                                                  │
  │    Base level: 1000.00                                   │
  │    AAPL: $200→$204 (return +2.00%)                       │
  │    MSFT: $400→$396 (return -1.00%)                       │
  │    GOOGL: $150→$153 (return +2.00%)                      │
  │    Weights: 1/3 each                                     │
  │                                                          │
  │  Expected:                                               │
  │    Weighted return = (2.00% + -1.00% + 2.00%) / 3        │
  │                    = 1.00%                                │
  │    New level = 1000.00 × 1.01 = 1010.00                  │
  │                                                          │
  │  Test checks:                                            │
  │    ✅ Level is 1010.00                                    │
  │    ✅ Return is +1.00%                                    │
  │    ✅ Status is CANDIDATE                                 │
  │    ✅ Used Decimal (not float!)                            │
  └──────────────────────────────────────────────────────────┘
```

### 2. FX Conversion Tests

```
  ┌──────────────────────────────────────────────────────┐
  │  TEST: Convert GBP stock to USD                      │
  │                                                      │
  │  Setup:                                              │
  │    SHEL (GBP): £65.00                                │
  │    GBP/USD rate: 1.2700                              │
  │                                                      │
  │  Expected:                                           │
  │    SHEL in USD = £65.00 × 1.2700 = $82.55            │
  │                                                      │
  │  Checks:                                             │
  │    ✅ Conversion is correct                           │
  │    ✅ Handles missing FX rate gracefully              │
  │    ✅ USD stocks are NOT converted (rate = 1.0)       │
  └──────────────────────────────────────────────────────┘
```

### 3. Validation Rule Tests

```
  ┌──────────────────────────────────────────────────────┐
  │  TEST: MISSING_PRICE rule flags missing data         │
  │                                                      │
  │  Setup:                                              │
  │    17 active constituents                            │
  │    14 prices loaded (3 missing)                      │
  │                                                      │
  │  Expected:                                           │
  │    Rule verdict: FAIL                                │
  │    Message mentions: AMZN, NVDA, META                │
  │                                                      │
  │  TEST: LARGE_DEVIATION rule catches big moves        │
  │                                                      │
  │  Setup:                                              │
  │    Previous level: 1000.00                           │
  │    Current level: 1062.00 (+6.2%)                    │
  │                                                      │
  │  Expected:                                           │
  │    Rule verdict: WARN                                │
  │    Message mentions: +6.2%, threshold 5%             │
  └──────────────────────────────────────────────────────┘
```

### 4. Incident Tests

```
  ┌──────────────────────────────────────────────────────┐
  │  TEST: Creating incident creates audit log           │
  │                                                      │
  │  Action: Create P2 incident "Missing prices"         │
  │                                                      │
  │  Expected:                                           │
  │    ✅ Incident created with status OPEN               │
  │    ✅ Severity is P2                                  │
  │    ✅ Audit log entry created (action=CREATE)         │
  │    ✅ Timestamp is recorded                           │
  │                                                      │
  │  TEST: Updating incident logs the change             │
  │                                                      │
  │  Action: Change status from OPEN → INVESTIGATING     │
  │                                                      │
  │  Expected:                                           │
  │    ✅ Status updated                                  │
  │    ✅ Audit log: field=status, old=OPEN, new=INVEST.  │
  └──────────────────────────────────────────────────────┘
```

---

## 🛠️ Testing Tools We Use

```
  ┌──────────────────────────────────────────────────────────┐
  │  Tool         │ What It Does                             │
  ├───────────────┼──────────────────────────────────────────┤
  │  pytest       │ Test runner (finds and runs all tests)   │
  │               │ Most popular Python testing framework    │
  │               │                                          │
  │  pytest-asyncio│ Run async tests (our DB calls are async)│
  │               │                                          │
  │  conftest.py  │ Shared test setup (fixtures)             │
  │               │ Database sessions, sample data           │
  │               │                                          │
  │  factories    │ Create test data quickly                 │
  │               │ "Give me a fake constituent"             │
  │               │                                          │
  │  coverage     │ Shows which lines are tested             │
  │               │ "80% of code is covered" etc.            │
  └───────────────┴──────────────────────────────────────────┘
```

---

## 📐 Fixtures — Reusable Test Setup

```
  A FIXTURE is reusable setup code that many tests need.

  Problem: Every test needs a database session and sample data.
  Writing this setup in EVERY test = lots of duplicate code!

  Solution: Put shared setup in conftest.py as fixtures:

  ┌──────────────────────────────────────────────────────────┐
  │  # conftest.py                                           │
  │                                                          │
  │  @pytest.fixture                                         │
  │  async def db_session():                                 │
  │      """Give each test a fresh database session."""      │
  │      async with test_engine.begin() as conn:             │
  │          session = AsyncSession(bind=conn)                │
  │          yield session                                    │
  │          await session.rollback()  # Clean up after test │
  │                                                          │
  │  @pytest.fixture                                         │
  │  async def sample_constituents(db_session):              │
  │      """Create 3 test constituents."""                   │
  │      stocks = [                                          │
  │          Constituent(ticker="AAPL", name="Apple"),       │
  │          Constituent(ticker="MSFT", name="Microsoft"),   │
  │          Constituent(ticker="GOOGL", name="Alphabet"),   │
  │      ]                                                   │
  │      for s in stocks:                                    │
  │          db_session.add(s)                               │
  │      await db_session.flush()                             │
  │      return stocks                                       │
  └──────────────────────────────────────────────────────────┘

  Usage in tests:
  ┌──────────────────────────────────────────────────────────┐
  │  async def test_calculation(db_session, sample_const.):  │
  │      # db_session and sample data are ready to use!      │
  │      result = await calculate(db_session, today)         │
  │      assert result.level_pr > 0                          │
  └──────────────────────────────────────────────────────────┘

  The fixture is injected automatically by its name!
```

---

## ⚠️ Financial Testing: Special Considerations

```
  ╔═══════════════════════════════════════════════════════════╗
  ║  Financial calculations have SPECIAL testing needs:       ║
  ╠═══════════════════════════════════════════════════════════╣
  ║                                                           ║
  ║  1. USE DECIMAL, NEVER FLOAT                              ║
  ║     float: 0.1 + 0.2 = 0.30000000000000004 ❌            ║
  ║     Decimal: 0.1 + 0.2 = 0.3 ✅                          ║
  ║                                                           ║
  ║  2. TEST EDGE CASES:                                      ║
  ║     • Zero price (division by zero)                       ║
  ║     • Negative price (should this be possible?)           ║
  ║     • Very large numbers ($999,999.99)                    ║
  ║     • Very small returns (0.0001%)                        ║
  ║                                                           ║
  ║  3. TEST KNOWN ANSWERS:                                   ║
  ║     Calculate by hand, then verify the code matches.      ║
  ║     "I know the answer should be 1010.65"                 ║
  ║                                                           ║
  ║  4. TEST BOUNDARY CONDITIONS:                             ║
  ║     • Exactly at +5% threshold (is it PASS or WARN?)      ║
  ║     • Exactly 2 days stale (is it PASS or STALE?)         ║
  ║     • Weight drift at exactly 2% boundary                 ║
  ║                                                           ║
  ╚═══════════════════════════════════════════════════════════╝
```

### Example: Testing the ±5% Threshold
```
  ┌──────────────────────────────────────────────────────┐
  │  test_deviation_at_exactly_5_percent():              │
  │    previous = 1000.00                                │
  │    current  = 1050.00  # exactly +5%                 │
  │    → Should this be PASS or WARN?                    │
  │    → Our rule: >5% = WARN, so 5.00% = PASS          │
  │                                                      │
  │  test_deviation_at_5_point_01_percent():             │
  │    previous = 1000.00                                │
  │    current  = 1050.10  # +5.01%                      │
  │    → WARN ✅                                         │
  │                                                      │
  │  test_deviation_at_4_point_99_percent():             │
  │    previous = 1000.00                                │
  │    current  = 1049.90  # +4.99%                      │
  │    → PASS ✅                                         │
  └──────────────────────────────────────────────────────┘
```

---

## 🏃 Running Tests

```
  Commands:
  ┌─────────────────────────────────────────────────────┐
  │                                                     │
  │  Run ALL tests:                                     │
  │  $ pytest                                           │
  │                                                     │
  │  Run with verbose output:                           │
  │  $ pytest -v                                        │
  │                                                     │
  │  Run one specific test file:                        │
  │  $ pytest tests/test_calculation.py                 │
  │                                                     │
  │  Run one specific test:                             │
  │  $ pytest tests/test_calculation.py::test_pr_calc   │
  │                                                     │
  │  Run with coverage report:                          │
  │  $ pytest --cov=app --cov-report=term-missing       │
  │                                                     │
  │  Output example:                                    │
  │  ┌─────────────────────────────────────────────┐   │
  │  │ tests/test_calculation.py .....  [5 passed]  │   │
  │  │ tests/test_validation.py .......  [7 passed] │   │
  │  │ tests/test_incidents.py ....  [4 passed]     │   │
  │  │                                               │   │
  │  │ 16 passed in 2.3 seconds ✅                   │   │
  │  └─────────────────────────────────────────────┘   │
  │                                                     │
  └─────────────────────────────────────────────────────┘
```

---

## 📊 Code Coverage — How Much Is Tested?

```
  Coverage shows which lines of code ARE tested and which are NOT:

  ┌──────────────────────────────────────────────────────────┐
  │  File                        │ Coverage  │ Status        │
  ├─────────────────────────────┼───────────┼───────────────┤
  │ services/calculation.py      │ 95%       │ ✅ Great      │
  │ services/validation.py       │ 88%       │ ✅ Good       │
  │ services/ingestion.py        │ 72%       │ ⚠️ Needs more │
  │ api/v1/indices.py            │ 60%       │ ⚠️ Needs more │
  │ models/constituent.py        │ 100%      │ ✅ Perfect    │
  └──────────────────────────────┴───────────┴───────────────┘

  TARGET: >80% coverage for critical paths (calculation, validation)
  
  ⚠️ 100% coverage ≠ bug-free code!
  Coverage tells you WHAT'S tested, not HOW WELL it's tested.
```

---

## ❓ Interview Practice Questions

1. **"How do you test financial calculations?"**
   > *Answer: Use Decimal (never float) for precision. Write known-answer tests (calculate by hand first). Test edge cases: zero prices, very small returns, boundary conditions (exactly at thresholds). Use fixtures for repeatable test data. Run tests in CI on every commit.*

2. **"What's the testing pyramid?"**
   > *Answer: Many unit tests (fast, test individual functions), some integration tests (test components working together), few E2E tests (test entire workflow). Unit tests form the base — they're the most numerous, fastest to run, and easiest to debug when they fail.*

3. **"How do you decide what to test?"**
   > *Answer: Priority 1: Anything that calculates money (index levels, returns, FX). Priority 2: Safety mechanisms (validation rules, publish gate). Priority 3: Data integrity (ingestion, deduplication). Lower priority: formatting, display logic. The rule: "If a bug here would lose someone money, it MUST be tested."*

---

← [09 — Database Design](./09_database_design.md) | **Next:** [11 — System Design](./11_system_design.md) →
