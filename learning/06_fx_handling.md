# 🌍 FX Handling — Multi-Currency Index Calculations

> **Goal:** Understand why FX conversion matters, how it works, and the common traps to avoid.

---

## 📚 Why Do We Need FX Conversion?

```
  Our index has stocks from 3 countries:

  ┌──────────────────────────────────────────────────┐
  │                                                  │
  │  🇺🇸 15 US stocks    → Priced in USD ($)         │
  │  🇬🇧 1 UK stock      → SHEL priced in GBP (£)   │
  │  🇪🇺 1 European stock → SAP priced in EUR (€)    │
  │                                                  │
  └──────────────────────────────────────────────────┘

  Problem: You can't mix different currencies!

  ┌──────────────────────────────────────────────────┐
  │                                                  │
  │  AAPL = $200                                     │
  │  SHEL = £65    ← How do you compare these?       │
  │  SAP  = €180   ← Can't add $ + £ + €!           │
  │                                                  │
  │  Solution: Convert EVERYTHING to USD first.       │
  │                                                  │
  └──────────────────────────────────────────────────┘
```

### Real-World Analogy
```
  Imagine you're comparing salaries:

  🇺🇸 Alice earns $100,000 per year
  🇬🇧 Bob earns £80,000 per year
  🇯🇵 Yuki earns ¥10,000,000 per year

  Who earns the most? You can't tell without converting!

  Using today's rates:
  Alice: $100,000
  Bob:   £80,000 × 1.27 = $101,600  ← Bob earns more in USD!
  Yuki:  ¥10M × 0.0067 = $67,000    ← Yuki earns less

  Same concept applies to stock prices in an index.
```

---

## 💱 FX Rate Basics

### What Is an FX Rate?

```
  An FX rate tells you how much one currency is worth in another.

  ╔═══════════════════════════════════════════════════════════╗
  ║                                                           ║
  ║  GBP/USD = 1.2700                                         ║
  ║                                                           ║
  ║  This means:                                              ║
  ║  1 British Pound (£) = 1.27 US Dollars ($)                ║
  ║                                                           ║
  ║  So £65.00 × 1.27 = $82.55                                ║
  ║                                                           ║
  ╠═══════════════════════════════════════════════════════════╣
  ║                                                           ║
  ║  EUR/USD = 1.0900                                         ║
  ║                                                           ║
  ║  This means:                                              ║
  ║  1 Euro (€) = 1.09 US Dollars ($)                         ║
  ║                                                           ║
  ║  So €180.00 × 1.09 = $196.20                              ║
  ║                                                           ║
  ╚═══════════════════════════════════════════════════════════╝
```

### ⚠️ THE MOST CONFUSING PART: Rate Direction

```
  This trips up even experienced people!

  ┌────────────────────────────────────────────────────────┐
  │                                                        │
  │  GBP/USD = 1.27   means  £1 = $1.27                   │
  │                    (multiply to get USD)                │
  │                                                        │
  │  USD/GBP = 0.787  means  $1 = £0.787                  │
  │                    (multiply to get GBP)                │
  │                                                        │
  │  They are INVERSES of each other:                      │
  │  1 / 1.27 = 0.787                                     │
  │  1 / 0.787 = 1.27                                     │
  │                                                        │
  │  ╔═══════════════════════════════════════════════╗     │
  │  ║  OUR SYSTEM uses: XXX/USD                     ║     │
  │  ║  (how many USD you get for 1 unit of XXX)     ║     │
  │  ║                                               ║     │
  │  ║  To convert TO USD:                           ║     │
  │  ║  Price_USD = Price_Local × FX_Rate            ║     │
  │  ║                                               ║     │
  │  ║  Always document your convention!             ║     │
  │  ╚═══════════════════════════════════════════════╝     │
  │                                                        │
  └────────────────────────────────────────────────────────┘
```

---

## 🧮 Step-by-Step: FX in Index Calculation

### Full Example with SHEL (GBP stock)

```
  ╔════════════════════════════════════════════════════════╗
  ║  GIVEN DATA:                                          ║
  ║                                                       ║
  ║  SHEL prices (in GBP):                                ║
  ║    Yesterday: £65.00                                   ║
  ║    Today:     £66.30                                   ║
  ║                                                       ║
  ║  GBP/USD FX rates:                                    ║
  ║    Yesterday: 1.2700                                   ║
  ║    Today:     1.2740                                   ║
  ╚════════════════════════════════════════════════════════╝

  Step 1: Convert BOTH days to USD
  ┌────────────────────────────────────────────────────────┐
  │  Yesterday: £65.00 × 1.2700 = $82.55                  │
  │  Today:     £66.30 × 1.2740 = $84.47                  │
  └────────────────────────────────────────────────────────┘

  Step 2: Calculate return in USD
  ┌────────────────────────────────────────────────────────┐
  │  Return = ($84.47 - $82.55) / $82.55                   │
  │  Return = $1.92 / $82.55                               │
  │  Return = +0.02326 = +2.326%                           │
  └────────────────────────────────────────────────────────┘

  Step 3: Compare to local return
  ┌────────────────────────────────────────────────────────┐
  │  Local return (GBP only):                              │
  │  (£66.30 - £65.00) / £65.00 = +2.000%                │
  │                                                        │
  │  USD return:  +2.326%                                  │
  │  GBP return:  +2.000%                                  │
  │  Difference:  +0.326%  ← This is the FX effect!       │
  │                                                        │
  │  GBP got STRONGER (1.2700 → 1.2740, +0.315%)          │
  │  So SHEL's return in USD is HIGHER than in GBP!        │
  └────────────────────────────────────────────────────────┘
```

### Why the Return Is Different
```
  The USD return has TWO components:

  ┌──────────────────────────────────────────────────────┐
  │                                                      │
  │  USD Return ≈ Stock Return + Currency Return          │
  │                                                      │
  │  Stock return (SHEL in GBP):   +2.000%               │
  │  Currency return (GBP→USD):    +0.315%               │
  │  ──────────────────────────────────────               │
  │  Combined (approximate):        +2.315%              │
  │  Exact formula result:          +2.326%              │
  │  (slight difference due to compounding)              │
  │                                                      │
  │  ┌─────────────────────────────────────────────┐     │
  │  │                                             │     │
  │  │  If GBP STRENGTHENS: USD return > GBP return│     │
  │  │  If GBP WEAKENS:     USD return < GBP return│     │
  │  │  If GBP UNCHANGED:   USD return = GBP return│     │
  │  │                                             │     │
  │  └─────────────────────────────────────────────┘     │
  │                                                      │
  └──────────────────────────────────────────────────────┘
```

---

## 📊 Exact Formula

```
  The combined return formula (for math lovers):

  R_usd = (1 + R_local) × (1 + R_fx) - 1

  Where:
  R_local = stock return in local currency
  R_fx    = FX rate change

  Example:
  R_local = +2.000% = 0.0200
  R_fx    = (1.2740 - 1.2700) / 1.2700 = +0.315% = 0.00315

  R_usd = (1 + 0.0200) × (1 + 0.00315) - 1
  R_usd = 1.0200 × 1.00315 - 1
  R_usd = 1.02321 - 1
  R_usd = 0.02321 = +2.321%

  Close to our direct calculation (+2.326%),
  tiny difference due to rounding.
```

---

## ⏰ Which FX Rate to Use?

```
  ┌──────────────────────────────────────────────────────────────┐
  │  FX rates change throughout the day. Which one do we use?    │
  │                                                              │
  │  ┌───────────────────────────────────────────────┐          │
  │  │  Option           │ When to use               │          │
  │  ├───────────────────┼───────────────────────────┤          │
  │  │  London 4PM fix   │ Industry standard for      │          │
  │  │  (WM/Reuters)     │ benchmark indices          │          │
  │  │                   │                            │          │
  │  │  NY market close  │ US-based indices            │          │
  │  │                   │                            │          │
  │  │  Real-time spot   │ Intraday calculations      │          │
  │  │                   │                            │          │
  │  │  Previous day     │ Fallback when today's       │          │
  │  │  close            │ rate not available          │          │
  │  └───────────────────┴───────────────────────────┘          │
  │                                                              │
  │  Our system: Uses daily closing rates from CSV               │
  │  (Good enough for demo/learning purposes)                    │
  │                                                              │
  └──────────────────────────────────────────────────────────────┘
```

---

## 🕳️ Common FX Traps (Avoid These!)

### Trap 1: Rate Direction Confusion
```
  ❌ WRONG:
  SHEL = £65, GBP/USD = 1.27
  Price_USD = £65 / 1.27 = $51.18  ← WRONG! (divided instead of multiplied)

  ✅ CORRECT:
  Price_USD = £65 × 1.27 = $82.55

  Rule: If your convention is "how many USD per 1 foreign unit"
        then you MULTIPLY.
```

### Trap 2: Cross Rates
```
  What if you need JPY/GBP but only have JPY/USD and GBP/USD?

  ┌──────────────────────────────────────┐
  │  JPY/USD = 0.0067                    │
  │  GBP/USD = 1.2700                    │
  │                                      │
  │  JPY/GBP = JPY/USD ÷ GBP/USD        │
  │  JPY/GBP = 0.0067 / 1.27            │
  │  JPY/GBP = 0.00528                   │
  └──────────────────────────────────────┘
```

### Trap 3: Weekend/Holiday Rates
```
  ┌──────────────────────────────────────────────────┐
  │  Mon  Tue  Wed  Thu  Fri  SAT  SUN  Mon  Tue    │
  │  1.27 1.28 1.27 1.26 1.27  ?    ?   1.28 1.29  │
  │                            ↑    ↑                │
  │                     No FX rates on weekends!     │
  │                     Use Friday's rate (1.27)     │
  └──────────────────────────────────────────────────┘
```

### Trap 4: Precision
```
  ┌──────────────────────────────────────────────────────┐
  │  FX rates need high precision!                       │
  │                                                      │
  │  ❌ GBP/USD = 1.27           (only 3 digits)        │
  │  ❌ GBP/USD = 1.270          (4 digits, not enough) │
  │  ✅ GBP/USD = 1.270000       (6 digits, good)       │
  │  ✅ GBP/USD = 1.2700         (4 decimal places OK)  │
  │                                                      │
  │  Why? Because we multiply by large numbers:          │
  │  A tiny difference in rate × millions of shares      │
  │  = significant dollar amount!                        │
  └──────────────────────────────────────────────────────┘
```

---

## 🧪 Practice: Calculate SHEL's Impact on the Index

```
  Given:
  - Index has 17 stocks (equal weight = 5.882%)
  - SHEL yesterday: £65.00, GBP/USD: 1.2700
  - SHEL today:     £66.30, GBP/USD: 1.2740
  - All other 16 stocks: combined return = +0.50%

  Task: What's the total portfolio return?

  Step 1: SHEL in USD
    Yesterday: £65.00 × 1.2700 = $82.55
    Today:     £66.30 × 1.2740 = $84.47

  Step 2: SHEL return in USD
    ($84.47 - $82.55) / $82.55 = +2.326%

  Step 3: Portfolio return
    = (16 × 5.882% × 0.50%) + (1 × 5.882% × 2.326%)
    = (94.118% × 0.50%) + (5.882% × 2.326%)
    = 0.471% + 0.137%
    = +0.608%

  Step 4: If yesterday's index was 1000.00
    Today: 1000.00 × 1.00608 = 1006.08

  SHEL contributed 0.137% out of the total 0.608%
  That's 22.5% of today's return from just one stock! 🎯
```

---

## ❓ Interview Practice Questions

1. **"How does FX conversion affect index returns?"**
   > *The USD return for a foreign stock includes both the stock's local return AND the currency movement. If the foreign currency strengthens, the USD return is higher than the local return. If it weakens, USD return is lower. This means an index with foreign stocks is exposed to currency risk.*

2. **"What's your FX rate convention?"**
   > *We use XXX/USD convention — how many US dollars per 1 unit of foreign currency. GBP/USD = 1.27 means £1 = $1.27. To convert to USD, we multiply: Price_USD = Price_Local × FX_Rate. This is clearly documented in our codebase.*

3. **"How do you handle a missing FX rate?"**
   > *We carry forward the last known rate and trigger a STALE_FX validation warning. If the rate is stale for >2 business days, we investigate — it might be a vendor data issue. The impact is usually small (FX moves slowly) but must be corrected.*

---

← [05 — Rebalancing](./05_rebalancing.md) | **Next:** [07 — FastAPI Architecture](./07_fastapi_architecture.md) →
