# Runbook: Stale Data Recovery

## Trigger
- Validation rule `STALE_PRICE` or `STALE_FX` fires
- Automated alert: Price/FX data not updated for >2 trading days
- Dashboard shows stale data indicator

## Severity Assessment

| Condition | Severity | Action |
|-----------|----------|--------|
| 1-2 stale prices | P3 | Monitor, carry forward |
| >5% constituents stale | P2 | Block publish, investigate |
| All prices stale | P1 | Escalate immediately |
| Stale FX rate | P3 (WARN) | Carry forward, monitor |

## Steps

### 1. Identify Affected Data
```sql
-- Find stale prices
SELECT ticker, MAX(date) as last_update, 
       CURRENT_DATE - MAX(date) as days_stale
FROM prices 
WHERE ticker IN (SELECT ticker FROM constituents WHERE active = true)
GROUP BY ticker
HAVING CURRENT_DATE - MAX(date) > 2
ORDER BY days_stale DESC;
```

### 2. Determine Root Cause
- [ ] Check CSV upload history — was today's file uploaded?
- [ ] Check data vendor status — any known outages?
- [ ] Check if market was closed (holiday/weekend)
- [ ] Check for exchange-specific trading halts

### 3. Resolution Options

**Option A: Upload fresh data**
1. Obtain latest price CSV from vendor
2. Go to system → ingest prices endpoint
3. Upload file via `POST /api/v1/prices/ingest`
4. Re-run validation: `POST /api/v1/validation/run?date=YYYY-MM-DD`

**Option B: Carry forward (confirmed holiday/suspension)**
1. Document reason for stale data
2. System automatically uses last known price in calculation
3. Create P4 incident for tracking
4. Monitor for next trading day update

**Option C: Manual price entry**
1. Obtain price from alternative source (exchange website, Bloomberg)
2. Insert via API or direct database
3. Log source in audit trail

### 4. Post-Resolution
- [ ] Verify validation passes after fix
- [ ] Re-run index calculation if needed
- [ ] Check publish gate status
- [ ] Document resolution in incident

## Escalation
- If unresolved after 1 hour: Escalate to team lead
- If market close approaching: Escalate to P1 immediately
