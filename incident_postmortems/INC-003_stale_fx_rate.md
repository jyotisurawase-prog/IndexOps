# INC-003: FX Rate Stale for 3 Days — GBP/USD

## Incident Summary
| Field | Value |
|-------|-------|
| **ID** | INC-003 |
| **Severity** | P3 — Moderate |
| **Status** | RESOLVED |
| **Start Time** | 2026-04-08 16:45 UTC |
| **End Time** | 2026-04-09 10:30 UTC |
| **Duration** | ~18 hours |
| **Impact** | SHEL (GBP-denominated) index contribution slightly inaccurate for 3 days |

## Timeline

| Time (UTC) | Event |
|------------|-------|
| 2026-04-04 | Last GBP/USD FX rate ingested (1.2740) |
| 2026-04-05-07 | Weekend (no trading) |
| 2026-04-07 | FX rate CSV for Monday not uploaded |
| 2026-04-07 16:35 | Validation: STALE_FX warning for GBP/USD |
| 2026-04-07 16:36 | Publish gate: REVIEW_REQUIRED |
| 2026-04-07 16:45 | Manually approved — Friday's rate used |
| 2026-04-08 16:35 | STALE_FX warning again (now 2+ business days stale) |
| 2026-04-08 16:45 | P3 incident created |
| 2026-04-08 17:00 | Investigation: FX CSV had wrong date format after vendor upgrade |
| 2026-04-08 17:30 | Vendor notified about format change |
| 2026-04-09 09:00 | Updated ingestion logic to handle new date format |
| 2026-04-09 09:30 | Backfilled Monday-Tuesday FX rates |
| 2026-04-09 10:00 | Recalculated Monday and Tuesday index levels with correct FX |
| 2026-04-09 10:30 | Incident resolved |

## Root Cause

The FX data vendor upgraded their system and changed the date format in the CSV from `YYYY-MM-DD` to `DD/MM/YYYY`. Our ingestion service silently rejected rows with unrecognized date formats and inserted zero rows for GBP/USD, causing the system to fall back to the last known rate (Friday's close).

## Impact Assessment

- SHEL is 1 of 17 constituents (~5.88% weight)
- GBP/USD moved from 1.2740 to 1.2680 over 2 days (-0.47%)
- Impact on index level: ~0.03% (5.88% × 0.47%)
- Below materiality threshold but still incorrect

## Corrective Actions

| Action | Owner | Status | Due |
|--------|-------|--------|-----|
| Add flexible date parsing to FX ingestion (multiple formats) | Dev Team | Done | 2026-04-10 |
| Add ingestion row count monitoring (alert if 0 rows ingested) | Dev Team | Done | 2026-04-10 |
| Create vendor change notification process | Ops Team | Done | 2026-04-12 |
| Add STALE_FX escalation: WARN at 1 day, FAIL at 3 days | Dev Team | Done | 2026-04-11 |
| Recalculate affected dates with correct FX rates | Dev Team | Done | 2026-04-09 |

## Lessons Learned

**What went well:**
- STALE_FX validation rule detected the issue
- Impact was small due to single-constituent exposure

**What went wrong:**
- Silent failure — ingestion didn't log/alert on zero rows
- Manual approval on day 1 without investigating root cause
- Took 2 business days to escalate from WARN to investigation

**What to improve:**
- Zero-row ingestion should always trigger alert
- WARN validations should trigger investigation, not just manual approval
- Establish vendor communication SLA for format/schema changes
- Document all expected data formats with version tracking
