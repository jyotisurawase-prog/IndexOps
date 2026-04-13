# INC-001: Missing Price Data — Vendor Feed Outage

## Incident Summary
| Field | Value |
|-------|-------|
| **ID** | INC-001 |
| **Severity** | P2 — Major |
| **Status** | RESOLVED |
| **Start Time** | 2026-04-01 16:35 UTC |
| **End Time** | 2026-04-01 17:20 UTC |
| **Duration** | 45 minutes |
| **Impact** | Index publication delayed by 45 minutes |

## Timeline

| Time (UTC) | Event |
|------------|-------|
| 16:30 | Market closes, daily pipeline triggered |
| 16:32 | Ingestion completes — 3 of 17 constituents missing |
| 16:33 | Validation runs — MISSING_PRICE flags for AMZN, NVDA, META |
| 16:33 | Publish gate returns BLOCKED |
| 16:33 | Auto-incident created (INC-001) |
| 16:35 | On-call engineer acknowledges incident |
| 16:40 | Root cause identified: CSV file had only 14 rows (vendor issue) |
| 16:50 | Contacted vendor — confirmed partial file delivery |
| 17:00 | Vendor provides corrected full CSV (17 tickers) |
| 17:05 | Re-ingested corrected CSV |
| 17:10 | Recalculated index level |
| 17:12 | Validation passes (all 7 rules PASS) |
| 17:15 | Publish gate returns APPROVED, index marked FINAL |
| 17:20 | Incident resolved, stakeholders notified |

## Root Cause

The data vendor's CSV export job timed out after processing 14 of 17 tickers due to a database connection pool exhaustion on their end. The partial file was delivered without error indication.

## 5 Whys

1. **Why was the data incomplete?** — Vendor's CSV had only 14 tickers
2. **Why didn't we detect the partial file earlier?** — Ingestion accepted partial data without row count validation
3. **Why no row count validation?** — Only column validation was implemented, not row count checks
4. **Why wasn't row count checking prioritized?** — It was in the backlog but not yet implemented
5. **Why?** — Focus was on calculation accuracy over ingestion completeness

## Corrective Actions

| Action | Owner | Status | Due |
|--------|-------|--------|-----|
| Add expected row count validation to ingestion service | Dev Team | Done | 2026-04-03 |
| Add vendor file completeness check (expected N tickers) | Dev Team | Done | 2026-04-05 |
| Request vendor add checksum/row count to CSV footer | Vendor Team | Pending | 2026-04-15 |
| Add monitoring alert for ingested row count < expected | Ops Team | Done | 2026-04-03 |

## Lessons Learned

**What went well:**
- Automated validation caught the issue before publication
- Auto-incident creation worked correctly
- Resolution within SLA (< 1 hour)

**What went wrong:**
- Ingestion service didn't validate completeness
- 45-minute delay in publication

**What to improve:**
- Pre-ingestion file validation (row count, checksum)
- Establish SLA with vendor for file completeness
- Add backup data source for critical constituents
