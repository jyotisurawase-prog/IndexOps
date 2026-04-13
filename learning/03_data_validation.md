# ✅ Data Validation & Quality — Catching Errors Before They Cause Damage

> **Goal:** Understand why data quality is the #1 priority in index operations and how our 7 validation rules work.

---

## 🎯 Why Should You Care About Data Quality?

```
  Imagine you're a pilot and your altitude instrument is wrong:

  ┌─────────────────────────────────────────────────────────┐
  │                                                         │
  │  Instrument says:  ✈️ Altitude: 10,000 ft               │
  │  Reality:          🏔️ Altitude: 5,000 ft                │
  │                                                         │
  │  BAD DATA = BAD DECISIONS = DISASTER                    │
  │                                                         │
  └─────────────────────────────────────────────────────────┘

  Same thing with index operations:

  ┌─────────────────────────────────────────────────────────┐
  │                                                         │
  │  Bad price data    →   Wrong index level calculated      │
  │  Wrong index level →   ETFs mispriced                    │
  │  ETFs mispriced    →   Investors lose real money          │
  │  Real money lost   →   Lawsuits + regulatory fines       │
  │                                                         │
  │  One wrong number can cost MILLIONS of dollars.          │
  │                                                         │
  └─────────────────────────────────────────────────────────┘
```

### Real-World Impact
```
  ╔═══════════════════════════════════════════════════════════════╗
  ║  In 2020, a major index provider published a wrong level     ║
  ║  due to a data error. Result:                                ║
  ║                                                              ║
  ║  - $500M+ in ETFs affected                                   ║
  ║  - Trading halted for hours                                  ║
  ║  - Regulatory investigation launched                         ║
  ║  - Company reputation damaged                                ║
  ║                                                              ║
  ║  All because ONE price was wrong. That's why we validate!   ║
  ╚═══════════════════════════════════════════════════════════════╝
```

---

## 🔍 Our 7 Validation Rules — Explained One by One

### Overview
```
  After calculating the index, we run 7 checks:

  ┌──────────────────┐     ┌──────────────────┐
  │                  │     │                  │
  │  Index Level     │────►│  7 Validation    │
  │  (CANDIDATE)     │     │  Rules           │
  │                  │     │                  │
  └──────────────────┘     └────────┬─────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    ▼               ▼               ▼
              ┌─────────┐    ┌─────────┐    ┌─────────┐
              │  PASS   │    │  WARN   │    │  FAIL   │
              │  ✅     │    │  ⚠️     │    │  ❌     │
              │ All good│    │ Review  │    │ BLOCK!  │
              └─────────┘    └─────────┘    └─────────┘
```

---

### Rule 1: MISSING_PRICE ❌

**What it checks:** Does every active stock have a price for today?

```
  ┌────────────────────────────────────────────────────────────┐
  │  We have 17 stocks in our index.                           │
  │  Today's prices received:                                  │
  │                                                            │
  │  AAPL  ✅ $204.00                                          │
  │  MSFT  ✅ $396.00                                          │
  │  GOOGL ✅ $153.00                                          │
  │  AMZN  ❌ NO PRICE!   ← Missing!                          │
  │  TSLA  ✅ $245.00                                          │
  │  META  ❌ NO PRICE!   ← Missing!                          │
  │  ...                                                       │
  │                                                            │
  │  Result: FAIL ❌ — 2 prices missing (AMZN, META)          │
  │  Action: BLOCK publishing! Something went wrong.           │
  └────────────────────────────────────────────────────────────┘
  
  Why it matters:
  If a price is missing, we can't calculate the return for 
  that stock. The index level would be WRONG.
```

**When it triggers:** FAIL  
**What happens:** Publish is BLOCKED, P2 incident auto-created  

---

### Rule 2: STALE_PRICE ⚠️

**What it checks:** Is any stock's price more than 2 trading days old?

```
  ┌────────────────────────────────────────────────────────┐
  │  Today is Wednesday, April 8                           │
  │                                                        │
  │  AAPL last price: April 8 (today)        ✅ Fresh     │
  │  MSFT last price: April 7 (yesterday)    ✅ OK        │
  │  GOOGL last price: April 4 (FRIDAY!)     ⚠️ STALE!   │
  │                                                        │
  │  GOOGL's price is 3+ business days old!                │
  │                                                        │
  │  Possible reasons:                                     │
  │  • Data vendor didn't send the update                  │
  │  • The stock is suspended from trading                 │
  │  • The exchange was closed (but we expected data)      │
  └────────────────────────────────────────────────────────┘
  
  Timeline:
  Mon   Tue   Wed   Thu   Fri | Mon   Tue   Wed
  Apr1  Apr2  Apr3  Apr4  Apr4| Apr7  Apr8  ← TODAY
        ▲                                     
  Last GOOGL price                           
  was here — 3 days ago!                      
  ════════════════════════════════             
          STALE ZONE (>2 days)               
```

**When it triggers:** WARN (first), FAIL (if >3 days)  
**What happens:** Flag for review  

---

### Rule 3: CONSTITUENT_COUNT 📊

**What it checks:** Do we have the right number of active stocks?

```
  ┌────────────────────────────────────────────────┐
  │  Expected: 17 active constituents              │
  │  Actual:   15 active constituents              │
  │                                                │
  │  ❌ FAIL — 2 constituents missing!             │
  │                                                │
  │  What could cause this:                        │
  │  • A merger happened and we didn't process it  │
  │  • A stock was delisted and we missed it       │
  │  • Database error                              │
  │  • Someone accidentally deactivated stocks     │
  └────────────────────────────────────────────────┘
```

**When it triggers:** FAIL  
**What happens:** Investigate immediately  

---

### Rule 4: LARGE_DEVIATION 📈📉

**What it checks:** Did the index move more than ±5% in a single day?

```
  ┌────────────────────────────────────────────────────────────┐
  │  Normal day:                                               │
  │  Index: 1000.00 → 1008.50 (+0.85%)  ✅ Totally normal    │
  │                                                            │
  │  Suspicious day:                                           │
  │  Index: 1000.00 → 1062.00 (+6.2%)   ⚠️ LARGE DEVIATION  │
  │                                                            │
  │  Why? Two possibilities:                                   │
  │                                                            │
  │  1️⃣ Data error (most likely):                              │
  │     Someone entered $2040 instead of $204 for AAPL         │
  │     → False huge return → Must fix the data!               │
  │                                                            │
  │  2️⃣ Real market event (less common):                       │
  │     Market crash/rally, pandemic panic, Fed announcement    │
  │     → Genuine move → OK to publish after verification      │
  │                                                            │
  │  The validation flags it; a HUMAN decides which one it is. │
  └────────────────────────────────────────────────────────────┘
  
  Visual:
  
  +5% ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ WARN threshold
       │                    ●  ← FLAGGED (above +5%)
  +3%  │              ●
  +1%  │   ●     ●
   0%  │──────────────────────── 
  -1%  │         ●
  -3%  │
  -5% ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ WARN threshold
       Mon  Tue  Wed  Thu  Fri
```

**When it triggers:** WARN  
**What happens:** Manual review required  

---

### Rule 5: DUPLICATE_DIVIDEND 💰💰

**What it checks:** Was the same dividend recorded twice?

```
  ┌────────────────────────────────────────────────────┐
  │  dividends table:                                  │
  │                                                    │
  │  Row 1: AAPL, $0.50, 2026-04-01  ← Original      │
  │  Row 2: AAPL, $0.50, 2026-04-01  ← DUPLICATE! ❌ │
  │                                                    │
  │  If we don't catch this:                           │
  │  NTR calculation adds the dividend TWICE           │
  │  NTR index is TOO HIGH → wrong number published   │
  └────────────────────────────────────────────────────┘
```

**When it triggers:** FAIL  
**What happens:** Remove duplicate, recalculate  

---

### Rule 6: STALE_FX ⚠️

**What it checks:** Are the FX rates (currency exchange rates) up to date?

```
  ┌────────────────────────────────────────────────────┐
  │  We have 2 non-USD stocks:                         │
  │  SHEL (GBP) and SAP (EUR)                         │
  │                                                    │
  │  FX rates needed:                                  │
  │  GBP/USD: Last updated March 31  ← OK             │
  │  EUR/USD: Last updated March 28  ← 4 DAYS OLD! ⚠️│
  │                                                    │
  │  With stale FX:                                    │
  │  SAP's USD price is calculated with an             │
  │  outdated exchange rate → slightly wrong           │
  └────────────────────────────────────────────────────┘
```

**When it triggers:** WARN (>2 days stale)  
**What happens:** Carry forward last rate, flag for investigation  

---

### Rule 7: WEIGHT_DRIFT ⚖️

**What it checks:** Have the weights drifted too far from their target?

```
  ┌────────────────────────────────────────────────────────────┐
  │  Equal weight target: 5.88% each (1/17)                   │
  │                                                            │
  │  After a month of trading without rebalance:               │
  │                                                            │
  │  NVDA: 8.2%  ← grew a lot! 📈 (drifted +2.3%)           │
  │  AAPL: 6.1%  ← slightly above target                      │
  │  BAC:  3.8%  ← stock dropped 📉 (drifted -2.1%)          │
  │  MSFT: 5.9%  ← basically on target ✅                     │
  │  ...                                                       │
  │                                                            │
  │  ⚠️ WARN: NVDA and BAC drifted >2% from target           │
  │  This might mean we need to rebalance sooner!             │
  │                                                            │
  │  Visual:                                                   │
  │  Target: ═════════ 5.88%                                  │
  │  NVDA:   ═════════════════ 8.2%   ← TOO HIGH             │
  │  BAC:    ══════ 3.8%              ← TOO LOW              │
  │  MSFT:   ═════════ 5.9%           ← Just right           │
  └────────────────────────────────────────────────────────────┘
```

**When it triggers:** WARN (>2% drift)  
**What happens:** Monitor, may trigger early rebalance  

---

## 🔄 The Complete Validation Pipeline

```
  ┌──────────┐    ┌─────────────┐    ┌───────────────┐    ┌──────────────┐
  │ INGEST   │───►│ CALCULATE   │───►│ VALIDATE      │───►│ PUBLISH GATE │
  │ CSV data │    │ Index Level │    │ Run 7 rules   │    │              │
  └──────────┘    └─────────────┘    └───────┬───────┘    └──────┬───────┘
                                             │                    │
                                     ┌───────┴───────┐    ┌──────┴───────┐
                                     │ Results       │    │ Decision     │
                                     │               │    │              │
                                     │ 7 PASS = ✅   │───►│ APPROVED ✅  │→ Publish!
                                     │ Any FAIL = ❌  │───►│ BLOCKED ❌   │→ Incident!
                                     │ WARN only = ⚠️│───►│ REVIEW ⚠️    │→ Human decides
                                     └───────────────┘    └──────────────┘
```

### Decision Matrix
```
  ╔══════════════════════════════════════════════════════════════════╗
  ║  Validation Results              →  Publish Decision            ║
  ╠══════════════════════════════════════════════════════════════════╣
  ║  All 7 rules PASS               →  ✅ APPROVED (auto-publish)  ║
  ║  Any rule FAIL                   →  ❌ BLOCKED (auto-incident)  ║
  ║  Some WARN, no FAIL             →  ⚠️ REVIEW (human decides)   ║
  ╚══════════════════════════════════════════════════════════════════╝
```

---

## 🧪 Practice: Spot the Problem!

```
  Scenario 1:
  ┌──────────────────────────────────────────────┐
  │  Today's prices loaded: 15 out of 17 stocks  │
  │  Missing: AMZN, TSLA                         │
  │  Which rule triggers?                         │
  └──────────────────────────────────────────────┘
  Answer: Rule 1 (MISSING_PRICE) → FAIL → BLOCKED

  Scenario 2:
  ┌──────────────────────────────────────────────┐
  │  All prices present                          │
  │  Index went from 1000 → 1072 (+7.2%)         │
  │  Which rule triggers?                         │
  └──────────────────────────────────────────────┘
  Answer: Rule 4 (LARGE_DEVIATION) → WARN → REVIEW

  Scenario 3:
  ┌──────────────────────────────────────────────┐
  │  All prices present, all fresh               │
  │  Index went from 1000 → 1008 (+0.8%)         │
  │  EUR/USD rate is 4 days old                   │
  │  Which rule triggers?                         │
  └──────────────────────────────────────────────┘
  Answer: Rule 6 (STALE_FX) → WARN → REVIEW
```

---

## 📊 Data Quality Metrics — What "Good" Looks Like

```
  ┌──────────────────────────────────────────────────────────┐
  │  Metric              │  Target    │  Our System          │
  ├──────────────────────┼────────────┼──────────────────────┤
  │  Price Coverage      │  >99.5%   │  17/17 = 100% ✅     │
  │  (% stocks w/ price) │           │                      │
  │                      │           │                      │
  │  Timeliness          │  <30 min  │  Publish within 15   │
  │  (time to publish)   │           │  min of market close │
  │                      │           │                      │
  │  Accuracy            │  100%     │  Manual spot checks  │
  │  (correct levels)    │           │  daily               │
  │                      │           │                      │
  │  False Positive Rate │  <5%      │  Track over time     │
  │  (wrong FAIL alerts) │           │                      │
  └──────────────────────┴────────────┴──────────────────────┘
```

---

## ❓ Interview Practice Questions

1. **"What validation checks would you run before publishing an index?"**
   > *I run 7 rules: missing price, stale price, constituent count, large deviation (>5%), duplicate dividend, stale FX, and weight drift (>2%). Any FAIL blocks publication. WARNs need human review.*

2. **"How do you decide the threshold for 'large deviation'?"**
   > *We set ±5% based on historical analysis of normal daily moves (typically <2%). This catches data errors while not flagging normal volatility. During major market events (COVID crash), we might temporarily widen the threshold.*

3. **"What's your approach: block everything or partial publish?"**
   > *We block the entire index level. A partially correct number is worse than no number because people might TRADE on it. Better to delay than to publish wrong data.*

---

← [02 — Corporate Actions](./02_corporate_actions.md) | **Next:** [04 — Incident Management](./04_incident_management.md) →
