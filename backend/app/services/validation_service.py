"""Validation Engine.

Runs rule-based checks on index calculations to detect data quality issues.
"""

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.constituent import Constituent
from app.models.index_level import IndexLevel
from app.models.price import Price
from app.models.rebalance import Dividend, FxRate
from app.models.validation_result import ValidationResult
from app.schemas.validation import ValidationRunResponse, ValidationResultResponse
from app.utils.constants import (
    INDEX_NAME, MAX_DAILY_DEVIATION_PCT, MAX_WEIGHT_DRIFT_PCT,
    STALE_FX_DAYS, VAL_PASS, VAL_FAIL, VAL_WARN,
)
from app.utils.decimal_utils import to_decimal
from app.utils.logger import logger


async def run_validation(db: AsyncSession, calc_date: date, index_name: str = INDEX_NAME) -> ValidationRunResponse:
    """Run all validation rules for a calculation date."""
    # Get the index level for this date
    result = await db.execute(
        select(IndexLevel).where(IndexLevel.index_name ==
                                 index_name, IndexLevel.date == calc_date)
    )
    index_level = result.scalar_one_or_none()

    if not index_level:
        return ValidationRunResponse(
            message=f"No index level found for {calc_date}",
            total_rules=0, passed=0, failed=0, warnings=0,
        )

    # Get active constituents
    const_result = await db.execute(select(Constituent).where(Constituent.active.is_(True)))
    constituents = const_result.scalars().all()

    results: list[ValidationResult] = []

    # Rule 1: Missing constituent price
    results.extend(await _check_missing_prices(db, calc_date, constituents, index_level.id))

    # Rule 2: Stale price (same as yesterday)
    results.extend(await _check_stale_prices(db, calc_date, constituents, index_level.id))

    # Rule 3: Constituent count mismatch
    results.extend(await _check_constituent_count(db, calc_date, constituents, index_level.id))

    # Rule 4: Large daily deviation
    results.extend(await _check_large_deviation(db, index_level))

    # Rule 5: Duplicate dividends
    results.extend(await _check_duplicate_dividends(db, calc_date, index_level.id))

    # Rule 6: Stale FX rate
    results.extend(await _check_stale_fx(db, calc_date, index_level.id))

    # Rule 7: Weight drift
    results.extend(await _check_weight_drift(db, constituents, index_level.id))

    # Persist results
    for r in results:
        db.add(r)
    await db.flush()

    passed = sum(1 for r in results if r.status == VAL_PASS)
    failed = sum(1 for r in results if r.status == VAL_FAIL)
    warnings = sum(1 for r in results if r.status == VAL_WARN)

    logger.info(
        f"Validation for {calc_date}: {passed} PASS, {failed} FAIL, {warnings} WARN")

    return ValidationRunResponse(
        message=f"Validation complete for {calc_date}",
        total_rules=len(results),
        passed=passed,
        failed=failed,
        warnings=warnings,
        results=[ValidationResultResponse.model_validate(r) for r in results],
    )


async def _check_missing_prices(
    db: AsyncSession, calc_date: date, constituents: list, index_level_id: int
) -> list[ValidationResult]:
    """Rule: Each active constituent must have a price on the calculation date."""
    results = []
    for c in constituents:
        price = await db.execute(
            select(Price).where(Price.ticker ==
                                c.ticker, Price.date == calc_date)
        )
        if not price.scalar_one_or_none():
            results.append(ValidationResult(
                index_level_id=index_level_id,
                rule_name="MISSING_PRICE",
                status=VAL_FAIL,
                message=f"No price found for {c.ticker} on {calc_date}",
                affected_ticker=c.ticker,
            ))
        else:
            results.append(ValidationResult(
                index_level_id=index_level_id,
                rule_name="MISSING_PRICE",
                status=VAL_PASS,
                message=f"Price available for {c.ticker}",
                affected_ticker=c.ticker,
            ))
    return results


async def _check_stale_prices(
    db: AsyncSession, calc_date: date, constituents: list, index_level_id: int
) -> list[ValidationResult]:
    """Rule: Price should differ from previous day (detect stale feeds)."""
    results = []
    prev_date = calc_date - timedelta(days=1)
    # Try to find the most recent trading day
    for c in constituents:
        today = await db.execute(
            select(Price).where(Price.ticker ==
                                c.ticker, Price.date == calc_date)
        )
        today_price = today.scalar_one_or_none()

        prev = await db.execute(
            select(Price).where(Price.ticker ==
                                c.ticker, Price.date < calc_date)
            .order_by(Price.date.desc()).limit(1)
        )
        prev_price = prev.scalar_one_or_none()

        if today_price and prev_price and today_price.close == prev_price.close:
            results.append(ValidationResult(
                index_level_id=index_level_id,
                rule_name="STALE_PRICE",
                status=VAL_WARN,
                message=f"Price for {c.ticker} unchanged from previous day ({today_price.close})",
                affected_ticker=c.ticker,
            ))
    return results


async def _check_constituent_count(
    db: AsyncSession, calc_date: date, constituents: list, index_level_id: int
) -> list[ValidationResult]:
    """Rule: Number of prices should match number of active constituents."""
    price_count = await db.execute(
        select(func.count()).select_from(Price).where(Price.date == calc_date)
    )
    actual = price_count.scalar()
    expected = len(constituents)

    if actual != expected:
        return [ValidationResult(
            index_level_id=index_level_id,
            rule_name="CONSTITUENT_COUNT",
            status=VAL_FAIL if actual < expected else VAL_WARN,
            message=f"Expected {expected} prices, got {actual}",
            affected_ticker=None,
        )]
    return [ValidationResult(
        index_level_id=index_level_id,
        rule_name="CONSTITUENT_COUNT",
        status=VAL_PASS,
        message=f"All {expected} constituent prices present",
        affected_ticker=None,
    )]


async def _check_large_deviation(db: AsyncSession, index_level: IndexLevel) -> list[ValidationResult]:
    """Rule: Daily return should not exceed threshold (detects missed corporate actions)."""
    if index_level.daily_return_pr is None:
        return []

    deviation = abs(float(index_level.daily_return_pr)) * 100
    if deviation > MAX_DAILY_DEVIATION_PCT:
        return [ValidationResult(
            index_level_id=index_level.id,
            rule_name="LARGE_DEVIATION",
            status=VAL_FAIL,
            message=f"Daily PR return of {deviation:.2f}% exceeds {MAX_DAILY_DEVIATION_PCT}% threshold",
            affected_ticker=None,
        )]
    elif deviation > MAX_DAILY_DEVIATION_PCT / 2:
        return [ValidationResult(
            index_level_id=index_level.id,
            rule_name="LARGE_DEVIATION",
            status=VAL_WARN,
            message=f"Daily PR return of {deviation:.2f}% is elevated",
            affected_ticker=None,
        )]
    return [ValidationResult(
        index_level_id=index_level.id,
        rule_name="LARGE_DEVIATION",
        status=VAL_PASS,
        message=f"Daily deviation {deviation:.2f}% within normal range",
        affected_ticker=None,
    )]


async def _check_duplicate_dividends(
    db: AsyncSession, calc_date: date, index_level_id: int
) -> list[ValidationResult]:
    """Rule: No duplicate dividends for same ticker on same date."""
    result = await db.execute(
        select(Dividend.ticker, func.count().label("cnt"))
        .where(Dividend.ex_date == calc_date)
        .group_by(Dividend.ticker)
        .having(func.count() > 1)
    )
    dupes = result.all()

    if dupes:
        return [
            ValidationResult(
                index_level_id=index_level_id,
                rule_name="DUPLICATE_DIVIDEND",
                status=VAL_FAIL,
                message=f"Duplicate dividend entries for {row.ticker} on {calc_date} (count: {row.cnt})",
                affected_ticker=row.ticker,
            )
            for row in dupes
        ]
    return [ValidationResult(
        index_level_id=index_level_id,
        rule_name="DUPLICATE_DIVIDEND",
        status=VAL_PASS,
        message="No duplicate dividends detected",
        affected_ticker=None,
    )]


async def _check_stale_fx(db: AsyncSession, calc_date: date, index_level_id: int) -> list[ValidationResult]:
    """Rule: FX rates should be updated within STALE_FX_DAYS."""
    results = []
    fx_result = await db.execute(
        select(FxRate.from_currency, FxRate.to_currency,
               func.max(FxRate.date).label("latest"))
        .group_by(FxRate.from_currency, FxRate.to_currency)
    )
    for row in fx_result.all():
        if row.latest and (calc_date - row.latest).days > STALE_FX_DAYS:
            results.append(ValidationResult(
                index_level_id=index_level_id,
                rule_name="STALE_FX",
                status=VAL_WARN,
                message=f"FX rate {row.from_currency}/{row.to_currency} last updated {row.latest}, "
                f"{(calc_date - row.latest).days} days ago",
                affected_ticker=None,
            ))
    if not results:
        results.append(ValidationResult(
            index_level_id=index_level_id,
            rule_name="STALE_FX",
            status=VAL_PASS,
            message="All FX rates are current",
            affected_ticker=None,
        ))
    return results


async def _check_weight_drift(
    db: AsyncSession, constituents: list, index_level_id: int
) -> list[ValidationResult]:
    """Rule: Check if constituent weights have drifted significantly from target."""
    results = []
    n = len(constituents)
    if n == 0:
        return results

    target_weight = to_decimal(1) / to_decimal(n)

    for c in constituents:
        actual_weight = to_decimal(c.weight)
        drift_pct = abs(
            float((actual_weight - target_weight) / target_weight * 100))

        if drift_pct > MAX_WEIGHT_DRIFT_PCT:
            results.append(ValidationResult(
                index_level_id=index_level_id,
                rule_name="WEIGHT_DRIFT",
                status=VAL_WARN,
                message=f"{c.ticker} weight {float(actual_weight):.4f} drifted {drift_pct:.2f}% from target {float(target_weight):.4f}",
                affected_ticker=c.ticker,
            ))
    if not results:
        results.append(ValidationResult(
            index_level_id=index_level_id,
            rule_name="WEIGHT_DRIFT",
            status=VAL_PASS,
            message="All weights within acceptable drift range",
            affected_ticker=None,
        ))
    return results
