# 🧮 Index Calculation — Step by Step

> **Goal:** By the end of this module, you'll be able to calculate an index level by hand AND understand exactly what the code does.

---

## 📚 Prerequisites

Before reading this, make sure you understand:
- What an index is (basket of stocks → one number)
- What PR and NTR mean (see Module 00)
- What "weight" means (how much each stock matters)

---

## 🎯 The Big Picture — What Are We Calculating?

Every trading day, we need to answer ONE question:

```
  ┌────────────────────────────────────────────────┐
  │                                                │
  │  "What is today's index value?"                │
  │                                                │
  │  Yesterday's index level was 1000.00           │
  │  How did our stocks perform today?             │
  │  What's the new number?                        │
  │                                                │
  └────────────────────────────────────────────────┘
```

The answer depends on ONE formula:

```
  ╔══════════════════════════════════════════════════╗
  ║                                                  ║
  ║  Today's Index = Yesterday's Index × (1 + R)     ║
  ║                                                  ║
  ║  where R = how much the portfolio returned today  ║
  ║                                                  ║
  ╚══════════════════════════════════════════════════╝
```

That's it! The rest is just figuring out what "R" is.

---

## 📝 Step 1: Get Yesterday's and Today's Prices

Let's use a tiny example with just 3 stocks:

```
  ┌─────────────────────────────────────────────┐
  │           PRICES (Closing)                   │
  ├──────────┬──────────────┬───────────────────┤
  │  Stock   │  Yesterday   │  Today            │
  ├──────────┼──────────────┼───────────────────┤
  │  AAPL    │  $200.00     │  $204.00          │
  │  MSFT    │  $400.00     │  $396.00          │
  │  GOOGL   │  $150.00     │  $153.00          │
  └──────────┴──────────────┴───────────────────┘
```

---

## 📝 Step 2: Calculate Each Stock's Return

**Formula for one stock's return:**

```
                  Today's Price  -  Yesterday's Price
  Return (r)  =  ────────────────────────────────────
                         Yesterday's Price
```

Let's calculate:

```
  AAPL:   ($204 - $200) / $200  =  $4 / $200  =  +0.0200  =  +2.00%  📈
  MSFT:   ($396 - $400) / $400  = -$4 / $400  =  -0.0100  =  -1.00%  📉
  GOOGL:  ($153 - $150) / $150  =  $3 / $150  =  +0.0200  =  +2.00%  📈
```

Visually:
```
  AAPL:  ████████████████████░░  +2.00%  ↑ Good day for Apple!
  MSFT:  ██████████░░░░░░░░░░░  -1.00%  ↓ Bad day for Microsoft
  GOOGL: ████████████████████░░  +2.00%  ↑ Good day for Google!
```

---

## 📝 Step 3: Calculate Portfolio Return (R)

Since we use **equal weight**, each stock matters equally:

```
  Weight of each stock = 1/N = 1/3 = 0.3333 (33.33%)

  Portfolio Return (R) = (weight × AAPL return) 
                       + (weight × MSFT return)
                       + (weight × GOOGL return)
```

Plugging in numbers:
```
  R = (0.3333 × 0.0200)     ← AAPL contributed +0.67%
    + (0.3333 × -0.0100)    ← MSFT contributed -0.33%
    + (0.3333 × 0.0200)     ← GOOGL contributed +0.67%
  
  R = 0.00667 + (-0.00333) + 0.00667
  
  R = 0.01000 = +1.00%
```

Let's visualize each stock's contribution:
```
  ┌──────────────────────────────────────────────────┐
  │  AAPL:  ████████████████   +0.67%  (helped!)     │
  │  MSFT:  ████████░░░░░░░   -0.33%  (hurt)        │
  │  GOOGL: ████████████████   +0.67%  (helped!)     │
  │  ─────────────────────────────────               │
  │  TOTAL:                    +1.00%  NET GAIN      │
  └──────────────────────────────────────────────────┘
```

---

## 📝 Step 4: Calculate Today's Index Level

```
  Yesterday's Index:  1000.00
  Portfolio Return:   +1.00% (or 0.01)

  ╔═══════════════════════════════════════════╗
  ║                                           ║
  ║  Today's Index = 1000.00 × (1 + 0.01)    ║
  ║  Today's Index = 1000.00 × 1.01          ║
  ║  Today's Index = 1010.00  ✅              ║
  ║                                           ║
  ╚═══════════════════════════════════════════╝
```

🎉 **That's it!** The index went from 1000.00 to 1010.00, meaning the market went up 1%.

---

## 🔄 Multi-Day Example (Building Intuition)

Let's see how the index evolves over a work week:

```
  ┌──────────┬────────────────┬─────────────────┬──────────────┐
  │ Day      │ Portfolio R    │ Calculation      │ Index Level  │
  ├──────────┼────────────────┼─────────────────┼──────────────┤
  │ Base Day │ —              │ Starting value   │ 1000.00      │
  │ Monday   │ +1.00%         │ 1000 × 1.01     │ 1010.00      │
  │ Tuesday  │ -0.50%         │ 1010 × 0.995    │ 1004.95      │
  │ Wednesday│ +0.30%         │ 1005 × 1.003    │ 1007.96      │
  │ Thursday │ -2.00%         │ 1008 × 0.980    │  987.80      │
  │ Friday   │ +1.50%         │  988 × 1.015    │ 1002.62      │
  └──────────┴────────────────┴─────────────────┴──────────────┘

  Visual chart:
  
  1015 │          
  1010 │    ●
  1005 │         ●        ●
  1000 ├─●─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─●─(1000 line)
   995 │                                    
   990 │                   ●
   985 │
       └──────────────────────────────
        Base  Mon  Tue   Wed  Thu   Fri
```

Notice: Even though we had some up and some down days, we ended close to where we started!

---

## 💰 NTR Calculation — Adding Dividends

NTR is just like PR, but we ADD dividend contributions.

### What happens when a stock pays a dividend?

```
  ┌─────────────────────────────────────────────────────────────┐
  │  SCENARIO: AAPL pays $0.50 dividend today                  │
  │                                                             │
  │  Step 1: Calculate price return (same as before)            │
  │          AAPL: ($204 - $200) / $200 = +2.00%               │
  │                                                             │
  │  Step 2: Calculate dividend contribution (NEW!)             │
  │          Dividend per share:    $0.50                       │
  │          Withholding tax (30%): $0.15                       │
  │          Net dividend:          $0.35                       │
  │                                                             │
  │          Dividend yield = $0.35 / $200 = 0.00175 = 0.175%  │
  │                                                             │
  │  Step 3: NTR return for AAPL                                │
  │          = price return + dividend yield                     │
  │          = 2.00% + 0.175%                                   │
  │          = 2.175%                                           │
  │                                                             │
  │  Step 4: Use this in portfolio calculation (same formula)   │
  └─────────────────────────────────────────────────────────────┘
```

### Visual: PR vs NTR over time
```
  With dividends reinvested, NTR always grows faster:

  1060 │                                    ╱ NTR 
  1050 │                                  ╱╱
  1040 │                               ╱╱╱
  1030 │                            ╱╱╱    ╱ PR
  1020 │                         ╱╱╱    ╱╱
  1010 │                      ╱╱╱   ╱╱╱
  1000 ├──────●──────────────╱──╱╱╱─────────
       │      ╲╲           ╱╱╱╱
   990 │       ╲╲       ╱╱╱╱
       └──────────────────────────────────── Days
       
  The gap between NTR and PR gets BIGGER over time
  because dividends are REINVESTED (compound effect).
```

---

## 🌍 FX Conversion — When Stocks Trade in Different Currencies

Our index has 15 USD stocks + SHEL (in GBP) + SAP (in EUR).

```
  Problem: How do you compare AAPL ($200) with SHEL (£65)?
  
  Solution: Convert everything to USD first!

  ┌─────────────────────────────────────────────────────┐
  │  SHEL trades in London at £65.00                    │
  │  Today's GBP/USD rate = 1.27                        │
  │  (meaning 1 British Pound = 1.27 US Dollars)        │
  │                                                     │
  │  SHEL price in USD = £65.00 × 1.27 = $82.55        │
  │                                                     │
  │  Now we can compare:                                │
  │  AAPL = $200.00  vs  SHEL = $82.55  (both in USD)  │
  └─────────────────────────────────────────────────────┘
```

---

## 🔧 The Divisor — Making the Index Continuous

### Problem It Solves:
```
  Without a divisor, non-market events would create false moves:

  Day 1: 3 stocks, index = 1050
  Day 2: We ADD a 4th stock to the index
  Day 2: Sum of 4 stocks = 1400
  
  Did the market go up 33%?? NO!
  We just added another stock.
  
  The DIVISOR adjusts so the index stays at 1050
  on the day we add the stock.
```

### How It Works:
```
  ┌────────────────────────────────────────────────────┐
  │  Index Level = Total Market Value / Divisor        │
  │                                                    │
  │  BEFORE adding stock:                              │
  │    Market Value = $10,500                          │
  │    Divisor = 10.0                                  │
  │    Index = $10,500 / 10.0 = 1050.00               │
  │                                                    │
  │  AFTER adding stock (same day):                    │
  │    Market Value = $14,000 (new stock adds $3,500)  │
  │    New Divisor = $14,000 / 1050.00 = 13.333       │
  │    Index = $14,000 / 13.333 = 1050.00  ✅ SAME!   │
  │                                                    │
  │  Next day (real market movement):                  │
  │    Market Value = $14,280 (+2%)                    │
  │    Index = $14,280 / 13.333 = 1071.00  📈         │
  └────────────────────────────────────────────────────┘
```

---

## ⚠️ Why We Use Decimal, NOT Float

This is critical for financial software:

```
  ┌──────────────────────────────────────────────────────┐
  │  In Python, using regular numbers (float):           │
  │                                                      │
  │  >>> 0.1 + 0.2                                       │
  │  0.30000000000000004   ← WRONG! Should be 0.3       │
  │                                                      │
  │  This tiny error COMPOUNDS over thousands of         │
  │  calculations. After a year, your index could        │
  │  be off by several points!                           │
  │                                                      │
  │  ════════════════════════════════════════════         │
  │                                                      │
  │  Using Decimal (what we do):                         │
  │                                                      │
  │  >>> Decimal('0.1') + Decimal('0.2')                 │
  │  Decimal('0.3')        ← CORRECT! Always exact.     │
  │                                                      │
  │  Rule: NEVER use float for money/financial math.     │
  └──────────────────────────────────────────────────────┘
```

---

## 🧪 Full Worked Example — Complete Daily Calculation

Let's walk through a REAL day in our system with 5 stocks:

```
═══════════════════════════════════════════════════════════
  DATE: April 2, 2026
  YESTERDAY'S INDEX (PR): 1000.00
  YESTERDAY'S INDEX (NTR): 1000.00
  NUMBER OF CONSTITUENTS: 5
  WEIGHT PER STOCK: 1/5 = 0.20 (20%)
═══════════════════════════════════════════════════════════

  STEP 1: GATHER PRICES
  ┌────────┬─────────────┬────────────┬─────────┬──────────┐
  │ Ticker │ Yesterday   │ Today      │ Change  │Currency  │
  ├────────┼─────────────┼────────────┼─────────┼──────────┤
  │ AAPL   │ $200.00     │ $204.00    │ +$4.00  │ USD      │
  │ MSFT   │ $400.00     │ $396.00    │ -$4.00  │ USD      │
  │ GOOGL  │ $150.00     │ $153.00    │ +$3.00  │ USD      │
  │ AMZN   │ $180.00     │ $180.00    │  $0.00  │ USD      │
  │ SHEL   │  £65.00     │  £66.30    │ +£1.30  │ GBP      │
  └────────┴─────────────┴────────────┴─────────┴──────────┘

  STEP 2: CONVERT SHEL TO USD
    FX Rate (GBP/USD): Yesterday = 1.2700, Today = 1.2740
    SHEL yesterday in USD: 65.00 × 1.2700 = $82.55
    SHEL today in USD:     66.30 × 1.2740 = $84.47

  STEP 3: CALCULATE INDIVIDUAL RETURNS
  ┌────────┬──────────────────────────────────┬──────────┐
  │ Ticker │ Calculation                       │ Return   │
  ├────────┼──────────────────────────────────┼──────────┤
  │ AAPL   │ (204 - 200) / 200               │ +2.000%  │
  │ MSFT   │ (396 - 400) / 400               │ -1.000%  │
  │ GOOGL  │ (153 - 150) / 150               │ +2.000%  │
  │ AMZN   │ (180 - 180) / 180               │  0.000%  │
  │ SHEL   │ (84.47 - 82.55) / 82.55         │ +2.326%  │
  └────────┴──────────────────────────────────┴──────────┘

  STEP 4: CALCULATE PORTFOLIO RETURN (PR)
    R_PR = (0.20 × 0.0200) + (0.20 × -0.0100) + (0.20 × 0.0200)
         + (0.20 × 0.0000) + (0.20 × 0.02326)
    
    R_PR = 0.00400 + (-0.00200) + 0.00400 + 0.00000 + 0.00465
    R_PR = 0.01065 = +1.065%

  STEP 5: TODAY'S INDEX LEVEL (PR)
  ╔═════════════════════════════════════════════════════╗
  ║  PR Today = 1000.00 × (1 + 0.01065)               ║
  ║  PR Today = 1000.00 × 1.01065                      ║
  ║  PR Today = 1010.65  ✅                             ║
  ╚═════════════════════════════════════════════════════╝

  STEP 6: NTR CALCULATION (if AAPL paid $0.50 dividend)
    AAPL net dividend yield = ($0.50 × 0.70) / $200 = 0.00175

    R_NTR = R_PR + (0.20 × 0.00175)  ← only AAPL paid dividend
    R_NTR = 0.01065 + 0.00035 = 0.01100

    NTR Today = 1000.00 × 1.01100 = 1011.00 ✅

  RESULT SUMMARY:
  ┌────────────────────────────────────┐
  │  PR Index:   1000.00 → 1010.65    │
  │  NTR Index:  1000.00 → 1011.00    │
  │  Difference: NTR is 0.35 higher   │
  │  (that's the dividend effect!)     │
  └────────────────────────────────────┘
```

---

## 🧠 What the Code Does (Simplified)

```python
# The core of calculation_service.py (simplified)

async def calculate_index_level(db, date):
    
    # Step 1: Get all active stocks
    constituents = get_active_constituents(db)
    weight = Decimal("1") / len(constituents)  # Equal weight
    
    # Step 2: For each stock, calculate return
    total_return_pr = Decimal("0")
    total_return_ntr = Decimal("0")
    
    for stock in constituents:
        today_price = get_price(db, stock.ticker, date)
        yesterday_price = get_previous_price(db, stock.ticker, date)
        
        # Convert to USD if needed
        if stock.currency != "USD":
            today_price = today_price * get_fx_rate(stock.currency)
            yesterday_price = yesterday_price * get_fx_rate_previous(stock.currency)
        
        # Individual return
        stock_return = (today_price - yesterday_price) / yesterday_price
        
        # Add weighted return to total
        total_return_pr += weight * stock_return
        
        # For NTR: add dividend contribution
        dividend = get_dividend(db, stock.ticker, date)
        if dividend:
            net_div = dividend * (1 - tax_rate) / yesterday_price
            total_return_ntr += weight * (stock_return + net_div)
        else:
            total_return_ntr += weight * stock_return
    
    # Step 3: Calculate new index level
    previous_level = get_previous_level(db, index_name)
    new_pr = previous_level.level_pr * (1 + total_return_pr)
    new_ntr = previous_level.level_ntr * (1 + total_return_ntr)
    
    # Step 4: Save as CANDIDATE (not yet validated)
    save_index_level(db, date, new_pr, new_ntr, status="CANDIDATE")
```

---

## ❓ Interview Practice Questions

Try answering these OUT LOUD before looking at the answers:

1. **"Walk me through how you'd calculate a price return index for 5 stocks."**
   > *Answer: Get yesterday's and today's prices, calculate each stock's return, multiply each by its weight (1/5), sum them up, multiply yesterday's index level by (1 + total return).*

2. **"What happens to the index when a constituent pays a dividend?"**
   > *Answer: For PR index — nothing directly (the price just naturally drops). For NTR — we add the net dividend (after 30% tax) to the return calculation, so NTR goes up relative to PR.*

3. **"Why do we use Decimal instead of float?"**
   > *Answer: Float has tiny rounding errors (0.1 + 0.2 ≠ 0.3 in float). These errors compound over thousands of daily calculations. Decimal gives exact results. In financial software, precision is critical.*

4. **"How does FX conversion work for a GBP stock in a USD index?"**
   > *Answer: Convert both yesterday's and today's prices to USD using each day's FX rate. The return in USD includes both the stock's local return AND any currency movement.*

---

← [00 — Domain Glossary](./00_domain_glossary.md) | **Next:** [02 — Corporate Actions](./02_corporate_actions.md) →
