# 🏢 Corporate Actions — When Companies Change Things

> **Goal:** Understand what corporate actions are, why they matter for indices, and how to handle each type step by step.

---

## 📚 What Is a Corporate Action?

A corporate action is **anything a company does that changes its stock data**.

```
  Think of it like this:

  ┌────────────────────────────────────────────────────────┐
  │  You're tracking a basketball player's stats.          │
  │                                                        │
  │  Points per game: 25, 28, 22, 30, 27...               │
  │                                                        │
  │  Then the league CHANGES the rules:                    │
  │  "3-pointers are now worth 4 points"                   │
  │                                                        │
  │  Suddenly his stats look weird:                        │
  │  25, 28, 22, 30, 27, 35, 38...  ← BIG jump!          │
  │                                                        │
  │  But he didn't get better — the RULES changed.         │
  │  You need to ADJUST for this so the stats             │
  │  still tell a meaningful story.                        │
  │                                                        │
  │  Corporate actions are the same thing for stocks.      │
  └────────────────────────────────────────────────────────┘
```

---

## 🔀 Type 1: Stock Split

The most common and easiest to understand.

### What Happens?
```
  BEFORE split (2:1):
  ┌──────────────────────────┐
  │  You own: 100 shares     │
  │  Price: $200 per share   │
  │  Total value: $20,000    │
  └──────────────────────────┘

           ↓ Stock Split ↓

  AFTER split (2:1):
  ┌──────────────────────────┐
  │  You own: 200 shares     │  ← doubled!
  │  Price: $100 per share   │  ← halved!
  │  Total value: $20,000    │  ← SAME!
  └──────────────────────────┘

  Think of it like cutting a pizza:
  🍕 → 🍕🍕
  You have more slices, but the same amount of pizza.
```

### Why Does It Matter for the Index?
```
  ┌─────────────────────────────────────────────────────┐
  │  THE PROBLEM:                                       │
  │                                                     │
  │  Monday:  NVDA price = $1300 (before split)         │
  │  Tuesday: NVDA price = $650  (after 2:1 split)      │
  │                                                     │
  │  If you don't adjust:                               │
  │  Return = ($650 - $1300) / $1300 = -50% ❌          │
  │                                                     │
  │  But NVDA didn't crash! The price halved because    │
  │  shares doubled. True return should be ~0%.         │
  │                                                     │
  │  THE FIX:                                           │
  │  Adjust yesterday's price for the split:            │
  │  Adjusted previous = $1300 / 2 = $650              │
  │  Return = ($650 - $650) / $650 = 0% ✅             │
  └─────────────────────────────────────────────────────┘
```

### Step-by-Step: Handling a Stock Split
```
  ┌─── Step 1 ──────────────────────────────────────────┐
  │  Detect the split from corporate_actions table       │
  │  NVDA: Split ratio = 2:1, Ex-date = 2026-04-15     │
  └─── Step 2 ──────────────────────────────────────────┘
  │  Adjust the PREVIOUS price (divide by split ratio)  │
  │  Old previous price: $1300                          │
  │  Adjusted previous:  $1300 / 2 = $650              │
  └─── Step 3 ──────────────────────────────────────────┘
  │  Update shares in the index                          │
  │  Old shares: 1000                                   │
  │  New shares: 1000 × 2 = 2000                       │
  └─── Step 4 ──────────────────────────────────────────┘
  │  Adjust the divisor so index level doesn't jump     │
  └─────────────────────────────────────────────────────┘
```

### Common Split Ratios
```
  ┌─────────────────────────────────────────────────┐
  │  2:1  →  Price halves, shares double             │
  │  3:1  →  Price drops to 1/3, shares triple       │
  │  4:1  →  Price drops to 1/4, shares quadruple    │
  │  10:1 →  Price drops to 1/10, shares multiply ×10│
  │                                                   │
  │  1:5 (REVERSE split) →  Price × 5, shares ÷ 5   │
  │       Used when stock price is "too low"          │
  └─────────────────────────────────────────────────┘
```

---

## 💰 Type 2: Cash Dividend

### What Happens?
```
  ┌────────────────────────────────────────────────────┐
  │  Apple says: "We made lots of money this quarter!  │
  │  Here's $0.50 per share for all shareholders."     │
  │                                                    │
  │  If you own 100 shares of AAPL:                    │
  │  You get: 100 × $0.50 = $50.00 cash! 💵           │
  │                                                    │
  │  BUT: On the ex-dividend date, the stock price     │
  │  drops by approximately the dividend amount.        │
  │                                                    │
  │  Why? Because new buyers after the ex-date         │
  │  WON'T receive this dividend, so the stock         │
  │  is worth slightly less to them.                   │
  └────────────────────────────────────────────────────┘
```

### The Dividend Timeline (IMPORTANT!)
```
  📢 Announcement     📋 Record Date     📅 Ex-Date     💵 Payment
  ═══════════════════════════════════════════════════════════════
  "We'll pay          "Who owns          "Price         "Money  
   $0.50/share"       shares today       adjusts        lands in
                      gets the           today"         accounts"
                      dividend"
                                            ↑
                                     THIS IS THE DAY
                                     THAT MATTERS FOR
                                     INDEX CALCULATION
```

### Impact on PR vs NTR
```
  ┌───────────────────────────────────────────────────────────┐
  │  AAPL: Price $200 → Price $199.50 (dropped by $0.50)     │
  │  Dividend: $0.50 per share                                │
  │                                                           │
  │  PR perspective (price only):                             │
  │    Return = ($199.50 - $200) / $200 = -0.25%             │
  │    "AAPL went down"                                       │
  │                                                           │
  │  NTR perspective (price + net dividend):                  │
  │    Tax = 30% of $0.50 = $0.15                             │
  │    Net dividend = $0.50 - $0.15 = $0.35                   │
  │    Return = ($199.50 - $200 + $0.35) / $200 = -0.075%    │
  │    "AAPL basically flat" (much less negative)             │
  │                                                           │
  │  GTR perspective (price + gross dividend):                │
  │    Return = ($199.50 - $200 + $0.50) / $200 = 0%         │
  │    "AAPL unchanged" (price drop exactly offset)           │
  └───────────────────────────────────────────────────────────┘
```

---

## 🤝 Type 3: Merger / Acquisition

### What Happens?
```
  ╔═══════════════════════════════════════════════════════════╗
  ║  Company A (in our index) buys Company B                  ║
  ║                                                           ║
  ║  Several scenarios:                                       ║
  ║                                                           ║
  ║  Scenario 1: Company B is NOT in our index                ║
  ║  → Usually nothing to do (A just gets bigger)             ║
  ║                                                           ║
  ║  Scenario 2: Company B IS in our index                    ║
  ║  → Remove B from the index                                ║
  ║  → Adjust divisor                                         ║
  ║  → Maybe add a replacement company                        ║
  ║                                                           ║
  ║  Scenario 3: BOTH are in our index                        ║
  ║  → Remove one (usually the target/acquired company)       ║
  ║  → Adjust weights and divisor                             ║
  ╚═══════════════════════════════════════════════════════════╝
```

### Example
```
  Our index has both JPM and BAC.
  JPM acquires BAC.

  Before:                          After:
  ┌──────────────────────┐        ┌──────────────────────┐
  │ 17 constituents      │        │ 16 constituents      │
  │ each ~5.88% weight   │   →    │ each ~6.25% weight   │
  │ includes JPM and BAC │        │ includes JPM only    │
  │                      │        │ BAC removed           │
  │ Divisor: 100.0       │        │ Divisor: 93.8 (adj.) │
  └──────────────────────┘        └──────────────────────┘

  Important: The index level should NOT change
  on the day of the merger adjustment!
```

---

## 🔄 Type 4: Spin-Off

### What Happens?
```
  One company splits into two separate companies:

  BEFORE spin-off:
  ┌──────────────────────────────┐
  │        BIG COMPANY           │
  │    (Price: $150/share)       │
  │                              │
  │  ┌────────┐  ┌────────────┐ │
  │  │Division│  │  Division  │ │
  │  │   A    │  │     B      │ │
  │  └────────┘  └────────────┘ │
  └──────────────────────────────┘

  AFTER spin-off:
  ┌──────────────────┐  ┌─────────────────┐
  │   COMPANY A      │  │   COMPANY B     │
  │  (Price: $100)   │  │  (Price: $50)   │
  │  (Original)      │  │  (New company)  │
  └──────────────────┘  └─────────────────┘
  
  $100 + $50 = $150 ← Same total value!

  For the index:
  - Keep Company A (adjusted price)
  - Maybe add Company B (if it qualifies)
  - Adjust divisor
```

---

## ❌ Type 5: Delisting

### What Happens?
```
  A stock is removed from the exchange (can't trade anymore).

  Reasons:
  ┌─────────────────────────────────────────┐
  │  💀 Bankruptcy (company goes bust)       │
  │  🏦 Going private (bought by PE firm)    │
  │  📉 Price too low (below $1 for months)  │
  │  ⚖️ Regulatory issues (fraud, etc.)      │
  └─────────────────────────────────────────┘

  Action needed:
  1. Remove the stock from the index IMMEDIATELY
  2. Use the LAST TRADED price for final calculation
  3. Adjust divisor and weights
  4. May trigger emergency rebalance to add replacement
  
  This is often a P1 incident — needs immediate handling!
```

---

## 📅 How Corporate Actions Flow Through Our System

```
  ┌─────────────────────────────────────────────────────────────┐
  │                                                             │
  │  DAY 1: Data arrives                                        │
  │  ┌──────────────────────────────────────────┐              │
  │  │ corporate_actions table:                  │              │
  │  │ ticker: NVDA                              │              │
  │  │ action_type: SPLIT                        │              │
  │  │ ratio: 2.0                                │              │
  │  │ ex_date: 2026-04-15                       │              │
  │  └──────────────────────────────────────────┘              │
  │         ↓                                                   │
  │  DAY 2: Ex-date arrives (April 15)                         │
  │  ┌──────────────────────────────────────────┐              │
  │  │ Calculation service:                      │              │
  │  │ 1. Check for any corporate actions today  │              │
  │  │ 2. NVDA split detected!                   │              │
  │  │ 3. Adjust previous price: $1300 → $650    │              │
  │  │ 4. Calculate return normally               │              │
  │  │ 5. Adjust shares: 1000 → 2000             │              │
  │  │ 6. Adjust divisor                          │              │
  │  └──────────────────────────────────────────┘              │
  │         ↓                                                   │
  │  DAY 3: Validation                                         │
  │  ┌──────────────────────────────────────────┐              │
  │  │ Verify:                                   │              │
  │  │ ✅ No large false deviation               │              │
  │  │ ✅ Shares updated correctly               │              │
  │  │ ✅ Index level continuous (no jump)        │              │
  │  └──────────────────────────────────────────┘              │
  │                                                             │
  └─────────────────────────────────────────────────────────────┘
```

---

## ⚠️ Common Mistakes to Avoid

```
  ❌ Mistake 1: NOT adjusting for stock split
     Result: Index shows massive false crash/gain
     
  ❌ Mistake 2: Using the WRONG date for dividends
     Should use ex-date, not payment date or record date
     
  ❌ Mistake 3: Double-counting a dividend
     Same dividend applied twice → NTR too high
     
  ❌ Mistake 4: Forgetting to adjust the divisor
     Result: Index level jumps/drops on the wrong day
     
  ❌ Mistake 5: Not handling a merger quickly enough
     Acquired stock stops trading → missing price → blocked publish
```

---

## 🧪 Practice Exercise

```
  SCENARIO: On April 15, NVDA does a 2:1 stock split.

  Given:
  - April 14: NVDA price = $1300, shares = 1000
  - April 15: NVDA price = $652 (post-split)
  - All other stocks unchanged

  Questions:
  1. What should NVDA's adjusted previous price be?
  2. What is NVDA's true return on April 15?
  3. Did NVDA go up or down?

  Answers:
  1. $1300 / 2 = $650 (adjusted for 2:1 split)
  2. ($652 - $650) / $650 = +0.31%
  3. NVDA went UP 0.31% (the $1300 → $652 drop is NOT real)
```

---

## ❓ Interview Practice Questions

1. **"A constituent does a 3:1 stock split. Walk me through what changes."**
   > *Price divides by 3, shares multiply by 3, total value unchanged. Adjust previous price for return calculation. Update shares in constituent table. Adjust divisor so index stays continuous.*

2. **"When should the divisor be adjusted for a cash dividend?"**
   > *For a PR index, regular dividends usually don't require divisor adjustment (the price drop is natural). For SPECIAL dividends (very large), the divisor may be adjusted to prevent distortion. NTR handles dividends through reinvestment calculation.*

3. **"How do you handle a merger where both companies are in the index?"**
   > *Remove the acquired company, keep the acquirer. Use the last traded price for the acquired company on the effective date. Recalculate weights (equal weight = 1/N_new). Adjust divisor so index level stays the same. May add a replacement company to maintain target constituent count.*

---

← [01 — Index Calculation](./01_index_calculation.md) | **Next:** [03 — Data Validation](./03_data_validation.md) →
