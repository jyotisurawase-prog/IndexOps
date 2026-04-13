# Runbook: Emergency Publish Block

## Trigger
- Publish gate returns `BLOCKED` decision
- Any P1/P2 validation failure
- Manual block request from management

## Immediate Actions (First 5 Minutes)

### 1. Acknowledge the Block
- [ ] Check dashboard — identify which validation rules failed
- [ ] Note the affected date and index name
- [ ] Check if automatic incident was created

### 2. Assess Impact
```
GET /api/v1/validation/results?date=YYYY-MM-DD&status=FAIL
```

Common failure scenarios:
| Failure | Root Cause | Urgency |
|---------|-----------|---------|
| MISSING_PRICE | Data not ingested | High — upload data |
| LARGE_DEVIATION | Genuine crash or data error | High — verify prices |
| CONSTITUENT_COUNT | Corporate action unprocessed | Medium — investigate |
| DUPLICATE_DIVIDEND | Data quality issue | Medium — remove duplicate |

### 3. Investigate Root Cause

**If MISSING_PRICE:**
→ Follow [Stale Data Runbook](./stale_data_runbook.md)

**If LARGE_DEVIATION (>5%):**
1. Check if market genuinely moved that much (news, market crash)
2. Verify individual stock prices against exchange data
3. If genuine: Override with manual approval
4. If data error: Correct prices and recalculate

**If CONSTITUENT_COUNT mismatch:**
1. Check for unprocessed corporate actions (merger, delisting)
2. Verify constituent list against official records
3. Process any missing corporate actions
4. Recount active constituents

### 4. Resolution Path

**Path A: Fix data and recalculate**
```
1. Fix underlying data issue
2. POST /api/v1/indices/calculate  (recalculate)
3. POST /api/v1/validation/run     (re-validate)
4. POST /api/v1/publish/evaluate   (re-evaluate gate)
```

**Path B: Manual override (confirmed genuine)**
```
POST /api/v1/publish/approve?date=YYYY-MM-DD&approved_by=your_name
```
⚠️ Only use when validation failure is a false positive (e.g., genuine market crash)

**Path C: Escalate**
If root cause unknown after 30 minutes:
- Escalate to team lead
- Consider publishing with known issues + disclaimer
- Document all findings for RCA

### 5. Post-Resolution
- [ ] Verify index level is FINAL
- [ ] Verify published_at timestamp is set
- [ ] Update incident with resolution details
- [ ] Notify stakeholders if delay exceeded SLA

## SLA
- Normal publication: Within 30 minutes of market close
- Blocked resolution: Within 1 hour
- Escalation: If unresolved after 1 hour
