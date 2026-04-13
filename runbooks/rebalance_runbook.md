# Runbook: Index Rebalance Execution

## Trigger
- Scheduled quarterly rebalance date
- Ad-hoc rebalance request (delisting, corporate action)

## Pre-Rebalance Checklist (T-5 to T-1)

- [ ] Rebalance YAML config file prepared and reviewed
- [ ] Additions: new constituent data verified (ticker, name, currency, shares)
- [ ] Removals: reason documented
- [ ] Price data available for all new constituents
- [ ] FX rates available for any new currencies
- [ ] Cross-check against official announcement

## Execution Steps (T-day, after market close)

### 1. Backup Current State
```sql
-- Save current constituents
SELECT * FROM constituents WHERE active = true;

-- Save current index level  
SELECT * FROM index_levels 
WHERE date = (SELECT MAX(date) FROM index_levels)
AND index_name = 'INDEXOPS-EW';
```

### 2. Apply Rebalance Config
```
POST /api/v1/rebalance/apply
Body: Upload rebalance_config.yaml
```

The system will:
- Deactivate removed constituents
- Add new constituents
- Recalculate equal weights (1/N)
- Validate weights sum to 1.0

### 3. Verify Changes
- [ ] Active constituent count matches expected N
- [ ] All weights equal to 1/N (±0.0001)
- [ ] Removed constituents marked inactive with removed_date
- [ ] New constituents have correct metadata

### 4. Calculate First Post-Rebalance Level (T+1)
```
POST /api/v1/indices/calculate
Body: { "date": "YYYY-MM-DD", "index_name": "INDEXOPS-EW" }
```

### 5. Validate
```
POST /api/v1/validation/run?date=YYYY-MM-DD
```
- [ ] All validations pass
- [ ] Index level change is reasonable (no large jump from rebalance alone)

### 6. Publish
```
POST /api/v1/publish/evaluate?date=YYYY-MM-DD
```

## Rollback Procedure

If rebalance was applied incorrectly:
1. Re-activate removed constituents
2. Deactivate incorrectly added constituents
3. Restore original weights
4. Recalculate index level
5. Document in incident report

## Post-Rebalance Monitoring (T+1 to T+5)
- [ ] Monitor daily validation results
- [ ] Check for unexpected large returns
- [ ] Verify weight drift within acceptable range
- [ ] Confirm new constituent prices are updating
