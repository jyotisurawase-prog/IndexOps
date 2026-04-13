# 🚨 Incident Management — When Things Go Wrong

> **Goal:** Learn the full lifecycle of handling incidents — from detection to resolution to learning from mistakes.

---

## 📚 What Is an Incident?

```
  An incident is any UNPLANNED event that disrupts 
  or could disrupt the index publication process.

  ┌────────────────────────────────────────────────────┐
  │                                                    │
  │  Think of it like a fire alarm system:              │
  │                                                    │
  │  🔥 Fire detected      → ⚠️ Alarm sounds          │
  │  👨‍🚒 Firefighters respond → 🔍 Find the source     │
  │  💧 Put it out          → ✅ All clear             │
  │  📝 Write report        → 📚 How to prevent next   │
  │                                                    │
  │  Our incident system works the SAME way:           │
  │                                                    │
  │  🐛 Error detected      → ⚠️ Incident created     │
  │  👩‍💻 Team investigates   → 🔍 Find root cause      │
  │  🔧 Fix applied         → ✅ Resolved              │
  │  📝 Write postmortem    → 📚 Prevent recurrence    │
  │                                                    │
  └────────────────────────────────────────────────────┘
```

---

## 🎨 Incident Severity — The 4 Levels

### Understanding Through Analogies

```
  ╔═════════════════════════════════════════════════════════════════════╗
  ║                                                                    ║
  ║  P1 — CRITICAL  🔴 "THE BUILDING IS ON FIRE"                     ║
  ║  ─────────────────────────────────────────────                     ║
  ║  What:  Index CANNOT be published at all                           ║
  ║  SLA:   Respond in 15 min, resolve in 1 hour                      ║
  ║  Feel:  Everyone drops what they're doing. All hands on deck.     ║
  ║                                                                    ║
  ║  Real examples:                                                    ║
  ║  • Complete data feed failure (no prices at all)                  ║
  ║  • Calculation engine crashes                                     ║
  ║  • WRONG index level was already published                        ║
  ║  • Database is down                                               ║
  ║                                                                    ║
  ║  ┌─────────────────────────────────────────────┐                  ║
  ║  │ 🔴 P1 alarm goes off at 4:35 PM             │                  ║
  ║  │ 📱 On-call engineer's phone buzzes          │                  ║
  ║  │ 💻 Manager gets notification                │                  ║
  ║  │ 🏃 Team assembles within 15 minutes         │                  ║
  ║  │ ⏰ Must resolve before market dependency    │                  ║
  ║  └─────────────────────────────────────────────┘                  ║
  ╠═════════════════════════════════════════════════════════════════════╣
  ║                                                                    ║
  ║  P2 — MAJOR  🟠 "THERE'S SMOKE SOMEWHERE"                        ║
  ║  ─────────────────────────────────────────                         ║
  ║  What:  Data quality issue affecting accuracy                     ║
  ║  SLA:   Respond in 30 min, resolve in 4 hours                    ║
  ║  Feel:  Urgent but not panic. Focused investigation.             ║
  ║                                                                    ║
  ║  Real examples:                                                    ║
  ║  • 3+ stocks have missing prices                                  ║
  ║  • Stock split not processed correctly                            ║
  ║  • FX rates haven't updated (affecting multi-currency stocks)    ║
  ║  • Large unexplained deviation in index level                    ║
  ║                                                                    ║
  ╠═════════════════════════════════════════════════════════════════════╣
  ║                                                                    ║
  ║  P3 — MODERATE  🟡 "SOMETHING SEEMS OFF"                         ║
  ║  ─────────────────────────────────────────                         ║
  ║  What:  Partial issue with workaround available                   ║
  ║  SLA:   Respond in 2 hours, resolve in 24 hours                  ║
  ║  Feel:  Noted, tracked, will fix during business hours.          ║
  ║                                                                    ║
  ║  Real examples:                                                    ║
  ║  • One stock has a stale price (using carry-forward)             ║
  ║  • Minor weight drift detected                                   ║
  ║  • Non-critical validation warning                               ║
  ║                                                                    ║
  ╠═════════════════════════════════════════════════════════════════════╣
  ║                                                                    ║
  ║  P4 — LOW  🔵 "NICE TO FIX SOMEDAY"                              ║
  ║  ─────────────────────────────────────                             ║
  ║  What:  Minor issue, doesn't affect operations                    ║
  ║  SLA:   Respond in 1 business day                                 ║
  ║  Feel:  Add to backlog, fix when convenient.                     ║
  ║                                                                    ║
  ║  Real examples:                                                    ║
  ║  • Dashboard display glitch                                       ║
  ║  • Log file formatting issue                                      ║
  ║  • Documentation needs updating                                   ║
  ║                                                                    ║
  ╚═════════════════════════════════════════════════════════════════════╝
```

---

## 🔄 Incident Lifecycle — Step by Step

```
   ┌──────────────────────────────────────────────────────────────────┐
   │                                                                  │
   │  ┌───────┐     ┌──────────────┐     ┌──────────┐     ┌───────┐ │
   │  │ OPEN  │────►│INVESTIGATING │────►│ RESOLVED │────►│CLOSED │ │
   │  │       │     │              │     │          │     │       │ │
   │  └───┬───┘     └──────┬───────┘     └────┬─────┘     └───────┘ │
   │      │                │                   │                      │
   │  "Something       "We're             "Fixed!          "RCA       │
   │   went wrong!"    looking           Normal ops        written,   │
   │                    into it"          restored"         lessons    │
   │                                                       learned"   │
   │                                                                  │
   └──────────────────────────────────────────────────────────────────┘
```

### Let's Walk Through a REAL Example

```
  ═══════════════════════════════════════════════════
  INCIDENT: INC-001 — Missing Price Data
  ═══════════════════════════════════════════════════

  4:30 PM  Market closes
           Daily pipeline starts automatically
          
  4:32 PM  ┌──────────────────────────────────┐
           │ 📥 INGEST                         │
           │ Loading prices CSV...             │
           │ Result: 14 of 17 stocks loaded    │
           │ Missing: AMZN, NVDA, META         │
           └──────────────────────────────────┘
          
  4:33 PM  ┌──────────────────────────────────┐
           │ 🧮 CALCULATE                      │
           │ Calculating index with 14 prices  │
           │ 3 stocks using carry-forward      │
           │ Index = 1008.42 (status: CANDIDATE)│
           └──────────────────────────────────┘
          
  4:34 PM  ┌──────────────────────────────────┐
           │ ✅ VALIDATE                       │
           │ Rule 1: MISSING_PRICE → FAIL ❌   │
           │   Missing: AMZN, NVDA, META       │
           │ Rule 2: STALE_PRICE → PASS ✅     │
           │ Rule 3: CONSTITUENT_COUNT → PASS  │
           │ Rule 4: LARGE_DEVIATION → PASS    │
           │ ...                               │
           └──────────────────────────────────┘
          
  4:34 PM  ┌──────────────────────────────────┐
           │ 🚫 PUBLISH GATE                   │
           │ Decision: BLOCKED ❌               │
           │ Reason: 1 validation FAIL         │
           │                                   │
           │ → Auto-creating incident INC-001  │
           │ → Severity: P2                    │
           │ → Status: OPEN                    │
           └──────────────────────────────────┘
          
  4:35 PM  📱 On-call engineer gets alert
           Status → INVESTIGATING
          
  4:40 PM  🔍 Engineer checks:
           "The CSV file only has 14 rows.
            Vendor sent an incomplete file."
          
  4:50 PM  📞 Contact vendor
           "Please re-send the complete file"
          
  5:00 PM  📥 Vendor sends corrected CSV (17 rows)
          
  5:05 PM  Engineer re-ingests the CSV
           Re-calculates index
           Re-validates → ALL PASS ✅
          
  5:10 PM  Publish gate → APPROVED ✅
           Index published!
           Status → RESOLVED
          
  Next day: Write RCA (root cause analysis)
           Status → CLOSED
```

---

## 📝 Root Cause Analysis (RCA) — Learning From Mistakes

### The 5 Whys Technique

This is the most common RCA method. Keep asking "Why?" until you find the true root cause.

```
  ┌──────────────────────────────────────────────────────────────┐
  │                                                              │
  │  Problem: Wrong index level published for 10 minutes         │
  │                                                              │
  │  Why 1: A stale price was used for AAPL                      │
  │    ↓                                                         │
  │  Why 2: The data feed didn't update AAPL's price             │
  │    ↓                                                         │
  │  Why 3: The vendor API hit a rate limit and failed silently  │
  │    ↓                                                         │
  │  Why 4: We had 3x more API calls than usual                 │
  │    ↓                                                         │
  │  Why 5: A new index was launched without capacity planning   │
  │    ↓                                                         │
  │  ╔════════════════════════════════════════════════════════╗  │
  │  ║ ROOT CAUSE: Missing capacity review process for       ║  │
  │  ║             new index launches                        ║  │
  │  ╚════════════════════════════════════════════════════════╝  │
  │                                                              │
  │  Fix: Add "capacity review" step to new index launch         │
  │       checklist. Set up API rate limit monitoring.            │
  │                                                              │
  └──────────────────────────────────────────────────────────────┘
```

### RCA Template (What You'd Write)
```
  ┌──────────────────────────────────────────────────┐
  │  📋 INCIDENT: INC-001                            │
  │  📅 DATE: April 1, 2026                          │
  │  🔴 SEVERITY: P2                                  │
  │                                                   │
  │  📜 TIMELINE:                                     │
  │  4:30  Market closes                              │
  │  4:33  Missing prices detected                    │
  │  4:34  Publish blocked                            │
  │  4:35  Engineer alerted                           │
  │  4:40  Root cause identified (vendor file issue)  │
  │  5:05  Fixed and published                        │
  │  Duration: 35 minutes                             │
  │                                                   │
  │  💥 IMPACT:                                       │
  │  - Publication delayed 35 minutes                 │
  │  - No wrong data published (blocked correctly)    │
  │                                                   │
  │  🔍 ROOT CAUSE:                                   │
  │  Vendor's export job timed out, sending only      │
  │  14 of 17 prices without error indication.        │
  │                                                   │
  │  🛠️ CORRECTIVE ACTIONS:                           │
  │  1. Add row count validation to ingestion         │
  │  2. Request vendor add row count to footer        │
  │  3. Add alert for < expected row count            │
  │                                                   │
  │  📚 LESSONS LEARNED:                               │
  │  ✅ What worked: Auto-blocking caught the issue   │
  │  ❌ What failed: No check for file completeness   │
  │  🔄 What to improve: Pre-ingestion validation     │
  └──────────────────────────────────────────────────┘
```

---

## 📊 How Incidents Work in Our System

### Creating an Incident
```
  Two ways incidents get created:

  ┌─────────────────────────────────────────────┐
  │  WAY 1: AUTOMATIC (preferred)               │
  │                                             │
  │  Validation fails → Publish BLOCKED →       │
  │  System auto-creates P2 incident            │
  │  (No human needed to notice the problem!)   │
  │                                             │
  ├─────────────────────────────────────────────┤
  │  WAY 2: MANUAL                              │
  │                                             │
  │  Human notices something wrong →            │
  │  Creates incident via dashboard or API      │
  │  Sets severity: P1/P2/P3/P4                 │
  │  Writes title and description               │
  └─────────────────────────────────────────────┘
```

### Audit Trail — Every Change is Tracked
```
  Every time someone updates an incident, we log it:

  ┌──────────────────────────────────────────────────────┐
  │  audit_logs table:                                    │
  │                                                      │
  │  Time     │ Who    │ What Changed │ Old    │ New      │
  │  ─────────┼────────┼──────────────┼────────┼─────────│
  │  4:34 PM  │ system │ created      │ —      │ OPEN     │
  │  4:35 PM  │ alice  │ status       │ OPEN   │ INVEST.  │
  │  4:40 PM  │ alice  │ cause        │ —      │ "vendor" │
  │  5:10 PM  │ alice  │ status       │ INVEST.│ RESOLVED │
  │  5:10 PM  │ alice  │ resolution   │ —      │ "re-sent"│
  │                                                      │
  │  This is CRITICAL for:                               │
  │  • Regulatory compliance                             │
  │  • Understanding what happened                       │
  │  • Training new team members                         │
  │  • Legal protection                                  │
  └──────────────────────────────────────────────────────┘
```

---

## 📏 Key Metrics to Know

```
  ┌────────────────────────────────────────────────────────────┐
  │                                                            │
  │  MTTD — Mean Time To Detection                             │
  │  "How fast do we NOTICE something is wrong?"               │
  │                                                            │
  │  ┌──────────┐              ┌──────────┐                   │
  │  │ Problem  │─── MTTD ────│ Detected │                   │
  │  │ occurs   │   (target:  │          │                   │
  │  │          │    <5 min)  │          │                   │
  │  └──────────┘              └──────────┘                   │
  │                                                            │
  │  MTTR — Mean Time To Resolution                            │
  │  "How fast do we FIX it?"                                  │
  │                                                            │
  │  ┌──────────┐              ┌──────────┐                   │
  │  │ Detected │─── MTTR ────│ Resolved │                   │
  │  │          │   (target:  │          │                   │
  │  │          │  <1hr P1)   │          │                   │
  │  └──────────┘              └──────────┘                   │
  │                                                            │
  │  Full timeline:                                            │
  │                                                            │
  │  Problem ──MTTD──► Detected ──MTTR──► Resolved            │
  │  occurs              ↑                                     │
  │                      │                                     │
  │              Our validation                                │
  │              system does this                              │
  │              automatically!                                │
  │                                                            │
  └────────────────────────────────────────────────────────────┘
```

---

## ❓ Interview Practice Questions

1. **"Walk me through how you'd handle a P1 incident where the wrong index level was published."**
   > *Immediately acknowledge the incident. Pull the published level if possible. Identify what went wrong — check validation results, check input data. Apply the fix (correct data, recalculate). Publish corrected level. Send correction notice to all clients. After resolution, conduct RCA with 5 Whys, document corrective actions.*

2. **"What's your incident escalation process?"**
   > *P1: Respond 15 min, escalate to team lead + management immediately. P2: Respond 30 min, escalate to team lead if unresolved after 30 min. P3: 2-hour response, normal queue. P4: 1 business day, backlog.*

3. **"How do you perform a root cause analysis?"**
   > *Use the 5 Whys technique — keep asking "Why did this happen?" until reaching the systemic root cause. Document timeline, impact, root cause, corrective actions, and lessons learned. Share with the team so everyone learns.*

---

← [03 — Data Validation](./03_data_validation.md) | **Next:** [05 — Rebalancing](./05_rebalancing.md) →
