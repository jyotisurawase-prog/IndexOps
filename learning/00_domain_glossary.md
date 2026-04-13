# 📖 Domain Glossary — Index Operations

> **Who is this for?** Complete beginners. If you've never worked with stock market indices before, start here.

---

## 🎯 What Even IS an Index?

Think of an index like a **shopping basket** 🛒

```
Imagine you go to the grocery store every day and buy:
  - 1 Apple    ($2.00)
  - 1 Banana   ($1.50)  
  - 1 Cherry   ($3.00)
  ─────────────────────
  Total: $6.50

Next day, prices change:
  - 1 Apple    ($2.10)  ← went up!
  - 1 Banana   ($1.40)  ← went down
  - 1 Cherry   ($3.20)  ← went up!
  ─────────────────────
  Total: $6.70

Your basket value went from $6.50 → $6.70 (+3.1%)
```

**A stock market index does the SAME thing, but with stocks instead of fruits!**

Instead of tracking fruit prices, an index tracks a basket of company stocks (like Apple, Microsoft, Google) and shows how their combined value changes over time.

---

## 🧱 Core Building Blocks (Must Know!)

### 1. Index
```
╔══════════════════════════════════════════════════╗
║              📊 INDEXOPS-EW INDEX                ║
║                                                  ║
║   A number that represents the value of a        ║
║   basket of stocks. Goes UP when stocks go up,   ║
║   goes DOWN when stocks go down.                 ║
║                                                  ║
║   Example: S&P 500, NASDAQ, INDEXOPS-EW          ║
╚══════════════════════════════════════════════════╝
```

**Real-world analogy:** An index is like a thermometer for the stock market. It doesn't show you every stock — it gives you one number that tells you "how is the market doing?"

### 2. Constituent
```
╔════════════════════════════════════════════╗
║           🏢 CONSTITUENT                   ║
║                                            ║
║   A single stock that's IN the index.      ║
║                                            ║
║   Our index has 17 constituents:           ║
║   AAPL, MSFT, GOOGL, AMZN, TSLA,         ║
║   META, NVDA, JPM, V, JNJ, WMT,          ║
║   PG, UNH, HD, BAC, SHEL, SAP            ║
╚════════════════════════════════════════════╝
```

**Real-world analogy:** If the index is a sports team, each constituent is a player on that team.

### 3. Index Level
```
Day 1:  Index Level = 1000.00    (starting point)
Day 2:  Index Level = 1005.23    (market went up 0.52%)
Day 3:  Index Level = 998.47     (market went down 0.67%)
Day 4:  Index Level = 1012.81    (market recovered +1.44%)
         ↑
         This number IS the index level
```

**Real-world analogy:** It's like a scoreboard. The number goes up when stocks do well, down when they don't.

### 4. Base Date & Base Level
```
 ┌────────────────────────────────────────────────────┐
 │  Every index starts somewhere:                      │
 │                                                     │
 │  Base Date:  Jan 1, 2026   (the "birthday")        │
 │  Base Level: 1000.00       (the starting score)     │
 │                                                     │
 │  After that, the level changes based on             │
 │  how stocks perform each day.                       │
 └────────────────────────────────────────────────────┘
```

---

## 📊 The Three Types of Returns (PR, NTR, GTR)

This is VERY important — it comes up in every index interview!

### Price Return (PR) — The Simple One
```
                     ONLY looks at stock price changes
                     IGNORES dividends completely

  Yesterday: AAPL = $200.00
  Today:     AAPL = $204.00
                     
  PR = ($204 - $200) / $200 = +2.0% ✅

  🍎 Analogy: Measuring only how much your house 
     value goes up, ignoring any rent income.
```

### Net Total Return (NTR) — Price + Dividends (After Tax)
```
                     Looks at price changes
                     PLUS dividends received
                     MINUS taxes on those dividends

  AAPL price:     $200 → $204      (+$4.00)
  AAPL dividend:  $0.50 per share
  Tax (30%):      $0.15
  Net dividend:   $0.35

  NTR = ($4.00 + $0.35) / $200 = +2.175% ✅

  🍎 Analogy: Measuring house value increase 
     PLUS rent income AFTER paying income tax.
```

### Gross Total Return (GTR) — Price + Dividends (Before Tax)
```
                     Looks at price changes
                     PLUS dividends received
                     NO tax deducted

  AAPL price:     $200 → $204      (+$4.00)
  AAPL dividend:  $0.50 per share
  No tax deducted

  GTR = ($4.00 + $0.50) / $200 = +2.25% ✅

  🍎 Analogy: Measuring house value increase 
     PLUS rent income BEFORE any taxes.
```

### Visual Comparison
```
         GTR (most return)
          │      
          │    NTR (middle)
          │      │
          │      │    PR (least return — no dividends)
          │      │      │
          ▼      ▼      ▼
  ┌──────────────────────────┐
  │ GTR  = Price + ALL divs  │  ← Always highest
  │ NTR  = Price + NET divs  │  ← In the middle
  │ PR   = Price only        │  ← Always lowest
  └──────────────────────────┘
  
  GTR ≥ NTR ≥ PR  (always true!)
```

---

## ⚖️ Weighting Schemes — How Much Does Each Stock Matter?

```
Imagine you have $1000 to invest in 5 stocks.
How do you split the money?

╔══════════════════════════════════════════════════════════╗
║  EQUAL WEIGHT (our project!)                             ║
║  ──────────────────────────                              ║
║  Every stock gets the same amount:                       ║
║  $200 each → 5 stocks × $200 = $1000                    ║
║  Each weight = 1/5 = 20%                                ║
║                                                          ║
║  ┌──────┬──────┬──────┬──────┬──────┐                   ║
║  │ AAPL │ MSFT │GOOGL │ AMZN │ TSLA │                   ║
║  │ 20%  │ 20%  │ 20%  │ 20%  │ 20%  │                   ║
║  └──────┴──────┴──────┴──────┴──────┘                   ║
╠══════════════════════════════════════════════════════════╣
║  MARKET-CAP WEIGHT (S&P 500 uses this)                   ║
║  ──────────────────────────────────                      ║
║  Bigger companies get more money:                        ║
║  Apple is $3T, Tesla is $800B → Apple gets 4x more      ║
║                                                          ║
║  ┌────────────┬────────┬──────┬────┬──┐                 ║
║  │   AAPL     │  MSFT  │GOOGL │AMZN│TS│                ║
║  │   40%      │  25%   │ 18%  │12% │5%│                 ║
║  └────────────┴────────┴──────┴────┴──┘                 ║
╠══════════════════════════════════════════════════════════╣
║  PRICE WEIGHT (Dow Jones uses this)                      ║
║  ──────────────────────────────                          ║
║  Higher-priced stocks get more weight:                   ║
║  $400 stock matters more than $50 stock                  ║
╚══════════════════════════════════════════════════════════╝
```

**Our project uses Equal Weight because:**
- Simplest to understand and calculate
- Each stock has weight = 1/N (where N = total stocks)
- Easy to verify: 17 stocks × ~5.88% = 100% ✓

---

## 🔧 Operations Terms — The Day-to-Day Work

### Divisor — The Magic Number
```
  Think of the divisor as an "adjustment knob" 🎛️

  WITHOUT divisor:
    Day 1: Index = sum of prices = $5000
    Day 2: Stock splits 2:1, price halves
    Day 2: Index = sum of prices = $2600  ← WRONG! Market didn't crash!

  WITH divisor:
    Index = sum of prices / divisor
    When stock splits, we adjust the divisor so the 
    index level stays the same.

  It's like recalibrating a weighing scale so it 
  still shows the right weight after you change batteries.
```

### Rebalance — The Quarterly Reset
```
  ┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐
  │  Q1     │     │  Q2     │     │  Q3     │     │  Q4     │
  │ Jan-Mar │───►│ Apr-Jun │───►│ Jul-Sep │───►│ Oct-Dec │
  │Rebalance│     │Rebalance│     │Rebalance│     │Rebalance│
  └─────────┘     └─────────┘     └─────────┘     └─────────┘
  
  Every quarter, we review:
  ✅ Should we add new stocks?
  ✅ Should we remove any stocks?
  ✅ Reset all weights back to equal (1/N)?
```

### Corporate Action — When Companies Do Stuff
```
  Events that change stock data:

  🔀 STOCK SPLIT:    1 share at $200 → 2 shares at $100
  💰 DIVIDEND:       Company pays $0.50 per share to owners  
  🤝 MERGER:         Company A buys Company B
  🔄 SPIN-OFF:       Company splits into two separate companies
  ❌ DELISTING:      Stock removed from exchange
```

### Ex-Dividend Date — The Important Day
```
  Timeline of a dividend:

  📢 Announcement → 📋 Record Date → 📅 Ex-Date → 💵 Payment
                                         ↑
                                    THIS is the day 
                                    that matters for 
                                    index calculation!
                                    
  On Ex-Date: stock price drops by ~dividend amount
  (because new buyers won't get this dividend)
```

---

## 📊 Data Quality Terms

### Why Does Data Quality Matter?
```
  ┌────────────────────────────────────────┐
  │         🚨 GARBAGE IN = GARBAGE OUT    │
  │                                        │
  │  Bad price data → Wrong index level    │
  │  Wrong index level → Wrong ETF price   │
  │  Wrong ETF price → People lose money!  │
  │                                        │
  │  This is why we validate EVERYTHING.   │
  └────────────────────────────────────────┘
```

| Term | Plain English | Example |
|------|--------------|---------|
| **Stale Price** | An old price that wasn't updated | AAPL showing Monday's price on Wednesday |
| **Missing Price** | No price at all for a stock on a trading day | TSLA has NULL for today |
| **Carry Forward** | Using yesterday's price when today's is missing | No price for GOOGL? Use yesterday's |
| **Validation Rule** | An automated check | "Is any stock's price older than 2 days?" |

---

## 🚨 Incident Severity — How Bad Is It?

```
  ╔═══════╦═════════════════════════╦══════════════════════╗
  ║  P1   ║  🔴 CRITICAL            ║  Fix in 1 HOUR      ║
  ║       ║  "THE HOUSE IS ON FIRE" ║  Index CAN'T publish ║
  ╠═══════╬═════════════════════════╬══════════════════════╣
  ║  P2   ║  🟠 MAJOR               ║  Fix in 4 HOURS     ║
  ║       ║  "Smoke detected"       ║  Data quality issue  ║
  ╠═══════╬═════════════════════════╬══════════════════════╣
  ║  P3   ║  🟡 MODERATE            ║  Fix in 24 HOURS    ║
  ║       ║  "Something smells off" ║  Workaround exists   ║
  ╠═══════╬═════════════════════════╬══════════════════════╣
  ║  P4   ║  🔵 LOW                 ║  Fix when possible   ║
  ║       ║  "Minor annoyance"      ║  Non-blocking       ║
  ╚═══════╩═════════════════════════╩══════════════════════╝
```

---

## 📤 Publishing Terms

```
  After calculating the index, it goes through a gate:

  ┌──────────┐     ┌──────────────┐     ┌──────────┐
  │CANDIDATE │───►│  VALIDATION   │───►│  FINAL   │ → Published! ✅
  │(just     │     │  (check for   │     │(approved │
  │calculated)│    │   errors)     │     │ & clean) │
  └──────────┘     └──────┬───────┘     └──────────┘
                          │
                          │ Failed?
                          ▼
                   ┌──────────┐
                   │ BLOCKED  │ → NOT published ❌
                   │(has      │   Create incident!
                   │ errors)  │
                   └──────────┘
```

| Term | What It Means |
|------|--------------|
| **CANDIDATE** | "We calculated the number, but haven't checked it yet" |
| **FINAL** | "We checked it, it's good, send it out!" |
| **BLOCKED** | "We checked it, something's wrong, DON'T send it!" |
| **Publish Gate** | The automated checkpoint between CANDIDATE and FINAL/BLOCKED |

---

## 🎯 Quick Reference Card

```
┌──────────────────────────────────────────────────────────┐
│                  INDEX OPS CHEAT SHEET                    │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Index = Basket of stocks → one number                   │
│  Constituent = One stock in the basket                   │
│  Weight = How much each stock matters (we use 1/N)       │
│  Divisor = Adjustment factor for continuity              │
│                                                          │
│  PR  = Price changes only                                │
│  NTR = Price changes + dividends - tax                   │
│  GTR = Price changes + dividends (no tax)                │
│                                                          │
│  Rebalance = Quarterly update of the basket              │
│  Corporate Action = Company event (split, dividend, etc) │
│  Validation = Data quality checks before publishing      │
│                                                          │
│  CANDIDATE → validate → FINAL (publish) or BLOCKED       │
│  Incidents: P1 (critical) → P2 → P3 → P4 (minor)       │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

**Next Module:** [01 — Index Calculation Deep Dive](./01_index_calculation.md) →
