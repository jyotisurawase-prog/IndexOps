# ⚖️ Rebalancing — Updating the Index Basket

> **Goal:** Understand what rebalancing is, when it happens, and how to execute one step by step.

---

## 📚 What Is Rebalancing?

```
  Remember: our index is a basket of stocks with equal weights.

  Over time, stocks that go UP take a bigger share,
  and stocks that go DOWN take a smaller share.

  ┌────────────── DAY 1 (after rebalance) ──────────────┐
  │                                                      │
  │  AAPL   ██████████████████  20% ← All equal!        │
  │  MSFT   ██████████████████  20%                      │
  │  GOOGL  ██████████████████  20%                      │
  │  AMZN   ██████████████████  20%                      │
  │  TSLA   ██████████████████  20%                      │
  │                                                      │
  └────────────── 3 MONTHS LATER ───────────────────────┘
  │                                                      │
  │  AAPL   ███████████████████████████  27% ← grew!    │
  │  MSFT   ██████████████████████  22%                  │
  │  GOOGL  ████████████████████  21%                    │
  │  AMZN   ███████████████  15% ← shrunk               │
  │  TSLA   ███████████████  15% ← shrunk               │
  │                                                      │
  │  Not equal anymore! Time to REBALANCE!               │
  └──────────────────────────────────────────────────────┘

  Rebalancing = Reset all weights back to 20% each
  (+ possibly add/remove stocks)
```

### Real-World Analogy
```
  Think of rebalancing like organizing your bookshelf:

  📚 Start of quarter:  Fiction 25% | Non-fiction 25% | Sci-fi 25% | History 25%
  
  📚 End of quarter:    Fiction 40% | Non-fiction 10% | Sci-fi 30% | History 20%
                        (you bought lots of fiction!)

  📚 Rebalance:         Move books around so each category is 25% again
                        Maybe remove one category, add a new one
```

---

## 📅 When Does Rebalancing Happen?

```
  ┌─────────────────────────────────────────────────────────┐
  │                                                         │
  │  SCHEDULED (planned):                                   │
  │  ┌─────┐    ┌─────┐    ┌─────┐    ┌─────┐             │
  │  │ Q1  │    │ Q2  │    │ Q3  │    │ Q4  │             │
  │  │ Mar │    │ Jun │    │ Sep │    │ Dec │             │
  │  └──┬──┘    └──┬──┘    └──┬──┘    └──┬──┘             │
  │     │          │          │          │                  │
  │  Jan─Feb─Mar─Apr─May─Jun─Jul─Aug─Sep─Oct─Nov─Dec      │
  │     ↑          ↑          ↑          ↑                  │
  │  Rebalance  Rebalance  Rebalance  Rebalance            │
  │  dates      dates      dates      dates                │
  │                                                         │
  │  Most indices rebalance QUARTERLY (every 3 months)      │
  │                                                         │
  ├─────────────────────────────────────────────────────────┤
  │                                                         │
  │  EMERGENCY (unplanned):                                 │
  │                                                         │
  │  • A stock gets DELISTED (removed from exchange)        │
  │  • A company goes BANKRUPT                              │
  │  • A major MERGER happens                               │
  │                                                         │
  │  → Must rebalance immediately (no waiting for quarter!) │
  │                                                         │
  └─────────────────────────────────────────────────────────┘
```

---

## 📋 The Rebalance Timeline (T-20 to T+5)

```
  ┌──────────────────────────────────────────────────────────────────┐
  │                                                                  │
  │  T-20 days: SELECTION DATE                                       │
  │  ╔══════════════════════════════════════════╗                    │
  │  ║  Review all candidates                   ║                    │
  │  ║  Decide who's IN and who's OUT           ║                    │
  │  ║  "NFLX meets criteria → ADD"             ║                    │
  │  ║  "BAC below threshold → REMOVE"          ║                    │
  │  ╚══════════════════════════════════════════╝                    │
  │                         ↓                                        │
  │  T-10 days: ANNOUNCEMENT                                        │
  │  ╔══════════════════════════════════════════╗                    │
  │  ║  Publish changes to the market           ║                    │
  │  ║  "On April 1, we will add NFLX and       ║                    │
  │  ║   remove BAC from our index"             ║                    │
  │  ╚══════════════════════════════════════════╝                    │
  │                         ↓                                        │
  │  T-5 days: PRO-FORMA FILE                                       │
  │  ╔══════════════════════════════════════════╗                    │
  │  ║  Share exact new weights with clients     ║                    │
  │  ║  ETF managers need this to prepare!       ║                    │
  │  ╚══════════════════════════════════════════╝                    │
  │                         ↓                                        │
  │  T-1 day: FINAL PREPARATION                                     │
  │  ╔══════════════════════════════════════════╗                    │
  │  ║  Double-check everything                  ║                    │
  │  ║  Verify new constituent data is ready     ║                    │
  │  ║  Prepare rebalance config file            ║                    │
  │  ╚══════════════════════════════════════════╝                    │
  │                         ↓                                        │
  │  T (market close): EFFECTIVE DATE 🎯                             │
  │  ╔══════════════════════════════════════════╗                    │
  │  ║  Apply the changes!                       ║                    │
  │  ║  1. Remove BAC                            ║                    │
  │  ║  2. Add NFLX                              ║                    │
  │  ║  3. Recalculate weights (1/N)             ║                    │
  │  ║  4. Adjust divisor                        ║                    │
  │  ╚══════════════════════════════════════════╝                    │
  │                         ↓                                        │
  │  T+1 to T+5: MONITORING                                         │
  │  ╔══════════════════════════════════════════╗                    │
  │  ║  Watch for issues:                        ║                    │
  │  ║  • Are new prices available?              ║                    │
  │  ║  • Any unexpected index jumps?            ║                    │
  │  ║  • Weight drift within range?             ║                    │
  │  ╚══════════════════════════════════════════╝                    │
  │                                                                  │
  └──────────────────────────────────────────────────────────────────┘
```

---

## 🧪 Worked Example: Adding NFLX, Removing BAC

### Before Rebalance
```
  ┌───────────────────────────────────────────────┐
  │  17 constituents, equal weight                 │
  │  Weight per stock: 1/17 = 5.882%              │
  │  Index level: 1050.00                          │
  │  Divisor: 100.0                                │
  │                                                │
  │  Stocks: AAPL, MSFT, GOOGL, AMZN, TSLA,      │
  │          META, NVDA, JPM, V, JNJ, WMT,        │
  │          PG, UNH, HD, BAC ← removing this     │
  │          SHEL, SAP                             │
  └───────────────────────────────────────────────┘
```

### Step 1: Remove BAC
```
  ┌──────────────────────────────────────────────────┐
  │  UPDATE constituents                              │
  │  SET active = false, removed_date = '2026-04-01' │
  │  WHERE ticker = 'BAC'                             │
  │                                                   │
  │  16 constituents remain                           │
  └──────────────────────────────────────────────────┘
```

### Step 2: Add NFLX
```
  ┌──────────────────────────────────────────────────┐
  │  INSERT INTO constituents                         │
  │  ticker = 'NFLX'                                  │
  │  name = 'Netflix Inc'                             │
  │  currency = 'USD'                                 │
  │  shares = 1000                                    │
  │  active = true                                    │
  │  added_date = '2026-04-01'                        │
  │                                                   │
  │  17 constituents now (16 + NFLX)                  │
  └──────────────────────────────────────────────────┘
```

### Step 3: Recalculate Weights
```
  New weight = 1 / 17 = 0.058824 (5.882%)

  ┌────────────────────────────────────────┐
  │  AAPL:   5.882%  ✅                    │
  │  MSFT:   5.882%  ✅                    │
  │  GOOGL:  5.882%  ✅                    │
  │  ... (all others) ...                  │
  │  NFLX:   5.882%  ✅ (new!)            │
  │  ──────────────────                    │
  │  TOTAL: 100.00%  ✅                    │
  │                                        │
  │  BAC:   removed  (active = false)      │
  └────────────────────────────────────────┘
```

### Step 4: Adjust Divisor
```
  ┌──────────────────────────────────────────────────────┐
  │                                                      │
  │  BEFORE (at market close):                           │
  │    Market Value (17 stocks with BAC) = $105,000      │
  │    Index Level = $105,000 / 100.0 = 1050.00          │
  │                                                      │
  │  AFTER (with NFLX instead of BAC):                   │
  │    Market Value (17 stocks with NFLX) = $108,500     │
  │                                                      │
  │  New Divisor = $108,500 / 1050.00 = 103.333          │
  │                                                      │
  │  CHECK: $108,500 / 103.333 = 1050.00 ✅             │
  │  Index level is UNCHANGED!                           │
  │                                                      │
  │  The next day, when prices move,                     │
  │  NFLX will contribute to the index normally.         │
  │                                                      │
  └──────────────────────────────────────────────────────┘
```

---

## 📦 Our YAML Config File

In our system, rebalances are defined in a YAML file:

```yaml
# rebalance_config.yaml

rebalance:
  effective_date: "2026-04-01"
  type: "quarterly"
  description: "Q2 2026 Regular Rebalance"
  
  changes:
    additions:
      - ticker: "NFLX"
        name: "Netflix Inc"
        shares: 1000
        currency: "USD"
    
    removals:
      - ticker: "BAC"
        reason: "Below market cap threshold"
```

What the system does when you upload this:
```
  1. Parse the YAML file
  2. Validate: no duplicate tickers, valid data
  3. Deactivate removed stocks (BAC → active=false)
  4. Add new stocks (NFLX → active=true)
  5. Set all weights to 1/N
  6. Verify weights sum to 1.0
  7. Log everything in audit trail
```

---

## ⚠️ Common Rebalance Problems

```
  ┌──────────────────────────────────────────────────────────────┐
  │  Problem                │  What Goes Wrong?                  │
  ├─────────────────────────┼────────────────────────────────────┤
  │  Wrong effective date   │  Old composition used for 1 day    │
  │                         │  → wrong index level calculated    │
  │                         │                                    │
  │  Missing price for new  │  Can't calculate index properly    │
  │  constituent            │  → publish blocked                 │
  │                         │                                    │
  │  Weights don't sum to   │  0.9998 or 1.0002 due to          │
  │  exactly 1.0            │  rounding → must adjust last stock │
  │                         │                                    │
  │  Divisor miscalculation │  Index level jumps/drops falsely   │
  │                         │  → looks like market moved         │
  │                         │                                    │
  │  Corporate action +     │  Two adjustments on same day       │
  │  rebalance on same day  │  → process sequentially!           │
  └──────────────────────────────────────────────────────────────┘
```

---

## ✅ Rebalance Checklist

```
  BEFORE (T-5 to T-1):
  □ YAML config file prepared and peer-reviewed
  □ New constituent data verified (ticker, name, currency, shares)
  □ Price data available for new stocks
  □ FX rates available for new currencies (if any)
  □ Cross-check with official announcement

  EXECUTION (T, after market close):
  □ Backup current state (constituent list + latest index level)
  □ Upload and apply rebalance config
  □ Verify constituent count matches expected
  □ Verify all weights equal 1/N
  □ Verify weights sum to 1.0

  AFTER (T+1 to T+5):
  □ First post-rebalance calculation produces reasonable level
  □ No large unexpected deviation
  □ New constituent prices updating daily
  □ Weight drift within acceptable range
```

---

## ❓ Interview Practice Questions

1. **"Walk me through the end-to-end rebalance process."**
   > *Selection (T-20): decide additions/removals. Announcement (T-10): publish changes. Pro-forma (T-5): share exact weights. Preparation (T-1): verify data. Execution (T): apply changes, set weights to 1/N, adjust divisor. Monitor (T+1 to T+5): verify everything works.*

2. **"What happens to the divisor when you add a new constituent?"**
   > *The new stock adds market value to the index. To keep the index level unchanged, we increase the divisor: New_Divisor = New_Market_Value / Current_Index_Level. This way, adding a stock doesn't create a false index jump.*

3. **"How do you handle a delisting between rebalance dates?"**
   > *Emergency rebalance. Remove the delisted stock immediately using last traded price. Adjust weights to 1/N_new. Adjust divisor. May add a replacement if one is on the reserve list. Create an incident to document the event.*

---

← [04 — Incident Management](./04_incident_management.md) | **Next:** [06 — FX Handling](./06_fx_handling.md) →
