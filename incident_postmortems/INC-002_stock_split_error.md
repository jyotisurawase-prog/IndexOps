# INC-002: Incorrect Stock Split Processing

## Incident Summary
| Field | Value |
|-------|-------|
| **ID** | INC-002 |
| **Severity** | P1 — Critical |
| **Status** | RESOLVED |
| **Start Time** | 2026-04-15 16:40 UTC |
| **End Time** | 2026-04-15 17:50 UTC |
| **Duration** | 70 minutes |
| **Impact** | Wrong index level calculated and briefly published |

## Timeline

| Time (UTC) | Event |
|------------|-------|
| 16:30 | Market closes, daily pipeline triggered |
| 16:32 | NVDA 2:1 stock split effective today |
| 16:33 | Calculation runs — uses post-split price ($650) with pre-split previous price ($1300) |
| 16:34 | NVDA return calculated as -50% (should be 0%) |
| 16:34 | Index level drops significantly |
| 16:35 | Validation LARGE_DEVIATION triggers (WARN, not FAIL for market-wide threshold) |
| 16:36 | Publish gate returns REVIEW_REQUIRED |
| 16:38 | Auto-approval process mistakenly approves (bug) |
| 16:38 | Wrong index level published |
| 16:40 | Manual monitoring detects anomalous -3.2% index drop |
| 16:42 | P1 incident raised manually |
| 16:50 | Root cause identified: stock split not applied to previous price |
| 17:10 | Previous day's NVDA price adjusted (1300 → 650) |
| 17:20 | Index recalculated with correct prices |
| 17:25 | Validation passes |
| 17:30 | Corrected index level published |
| 17:35 | Correction notice sent to all clients |
| 17:50 | Incident resolved |

## Root Cause

The corporate action processing system did not adjust NVDA's historical prices for the 2:1 stock split. The calculation engine compared the post-split closing price ($650) with the unadjusted previous close ($1300), resulting in a false -50% return for NVDA.

Additionally, the LARGE_DEVIATION validation rule only checked the overall index return threshold (±5%), not individual stock returns. The -50% NVDA return was diluted across 17 constituents, resulting in only ~-3.2% index return — above the -5% FAIL threshold.

## 5 Whys

1. **Why was the wrong index level published?** — Stock split wasn't applied to historical prices
2. **Why weren't historical prices adjusted?** — Corporate action was in the database but no auto-adjustment process
3. **Why no auto-adjustment?** — Feature was planned but not implemented yet
4. **Why did validation miss it?** — LARGE_DEVIATION checks index-level return, not individual stock returns
5. **Why was it auto-approved?** — Bug: REVIEW_REQUIRED was treated as APPROVED in edge case

## Corrective Actions

| Action | Owner | Status | Due |
|--------|-------|--------|-----|
| Implement stock split auto-adjustment for historical prices | Dev Team | Done | 2026-04-18 |
| Add INDIVIDUAL_STOCK_DEVIATION validation rule (>20% single stock) | Dev Team | Done | 2026-04-17 |
| Fix REVIEW_REQUIRED auto-approval bug | Dev Team | Done | 2026-04-16 |
| Add corporate action pre-check to daily pipeline | Dev Team | Done | 2026-04-20 |
| Add manual stock split verification step for first occurrence | Ops Team | Done | 2026-04-16 |
| Review all upcoming corporate actions for next 30 days | Ops Team | Done | 2026-04-16 |

## Lessons Learned

**What went well:**
- Manual monitoring caught the error within 10 minutes
- Correction published within 1 hour

**What went wrong:**
- Wrong level was briefly published to clients
- Corporate action handling was incomplete
- Validation didn't catch individual stock anomalies
- Auto-approval bug allowed REVIEW_REQUIRED to pass

**What to improve:**
- Individual stock return validation rule
- Corporate action processing pipeline (fully automated)
- REVIEW_REQUIRED must always require human approval
- Pre-market check for today's corporate actions
