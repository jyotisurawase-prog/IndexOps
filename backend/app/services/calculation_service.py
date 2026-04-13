"""Index Calculation Engine.

Computes Price Return (PR) and Net Total Return (NTR) index levels
using equal-weight methodology with Decimal precision.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.constituent import Constituent
from app.models.index_level import IndexLevel
from app.models.price import Price
from app.models.rebalance import Dividend, FxRate
from app.schemas.index import IndexCalculateResponse, IndexLevelResponse
from app.utils.constants import INDEX_NAME, BASE_INDEX_LEVEL, STATUS_CANDIDATE, DEFAULT_TAX_RATE
from app.utils.decimal_utils import to_decimal, round_financial, calculate_return
from app.utils.logger import logger


async def calculate_index_level(
    db: AsyncSession, calc_date: date, index_name: str = INDEX_NAME
) -> IndexCalculateResponse:
    """Calculate equal-weight PR and NTR index levels for a given date.

    Algorithm (Equal Weight):
      1. Get all active constituents
      2. For each constituent, get today's close and previous close
      3. Calculate individual stock return: r_i = (close_today - close_prev) / close_prev
      4. PR return = average of all r_i (equal weight)
      5. NTR return = PR return + dividend contribution (net of tax)
      6. New PR level = Previous PR level × (1 + PR return)
      7. New NTR level = Previous NTR level × (1 + NTR return)
    """
    # 1. Get active constituents
    result = await db.execute(select(Constituent).where(Constituent.active.is_(True)))
    constituents = result.scalars().all()

    if not constituents:
        return IndexCalculateResponse(message="No active constituents found")

    # 2. Get previous index level
    prev_level = await _get_previous_level(db, calc_date, index_name)
    prev_pr = to_decimal(
        prev_level.level_pr) if prev_level else to_decimal(BASE_INDEX_LEVEL)
    prev_ntr = to_decimal(
        prev_level.level_ntr) if prev_level else to_decimal(BASE_INDEX_LEVEL)
    divisor = to_decimal(prev_level.divisor) if prev_level else Decimal("1")

    # 3. Calculate individual returns
    returns: list[Decimal] = []
    dividend_contributions: list[Decimal] = []
    missing_tickers: list[str] = []

    for constituent in constituents:
        ticker = constituent.ticker
        currency = constituent.currency

        # Get today's price
        today_price = await _get_price(db, ticker, calc_date)
        if not today_price:
            missing_tickers.append(ticker)
            logger.warning(f"Missing price for {ticker} on {calc_date}")
            continue

        # Get previous price (most recent before calc_date)
        prev_price = await _get_previous_price(db, ticker, calc_date)
        if not prev_price:
            logger.warning(
                f"No previous price for {ticker}, using today's price (zero return)")
            returns.append(Decimal("0"))
            continue

        close_today = to_decimal(today_price.close)
        close_prev = to_decimal(prev_price.close)

        # Apply FX conversion if needed
        if currency != "USD":
            fx_rate = await _get_fx_rate(db, currency, "USD", calc_date)
            if fx_rate:
                close_today = close_today * to_decimal(fx_rate)
                # Get previous FX rate too
                prev_fx = await _get_fx_rate(db, currency, "USD", prev_price.date)
                if prev_fx:
                    close_prev = close_prev * to_decimal(prev_fx)

        # Stock return
        stock_return = calculate_return(close_today, close_prev)
        returns.append(stock_return)

        # Check for dividends on this date
        div_contribution = await _get_dividend_contribution(db, ticker, calc_date, close_prev)
        dividend_contributions.append(div_contribution)

    if not returns:
        return IndexCalculateResponse(message=f"No valid prices found for {calc_date}")

    # 4. Equal-weight average return
    n = Decimal(str(len(returns)))
    pr_return = round_financial(sum(returns) / n)

    # 5. NTR return = PR return + average dividend yield (net of tax)
    avg_div = round_financial(
        sum(dividend_contributions) / n) if dividend_contributions else Decimal("0")
    ntr_return = pr_return + avg_div

    # 6. New levels
    new_pr = round_financial(prev_pr * (Decimal("1") + pr_return))
    new_ntr = round_financial(prev_ntr * (Decimal("1") + ntr_return))

    # 7. Store result
    index_level = IndexLevel(
        index_name=index_name,
        date=calc_date,
        level_pr=float(new_pr),
        level_ntr=float(new_ntr),
        daily_return_pr=float(pr_return),
        daily_return_ntr=float(ntr_return),
        divisor=float(divisor),
        status=STATUS_CANDIDATE,
    )
    db.add(index_level)
    await db.flush()

    logger.info(
        f"Calculated {index_name} for {calc_date}: PR={new_pr}, NTR={new_ntr}, "
        f"constituents={len(returns)}, missing={len(missing_tickers)}"
    )

    return IndexCalculateResponse(
        message=f"Index calculated for {calc_date}. PR={new_pr}, NTR={new_ntr}. "
        f"Missing tickers: {missing_tickers}" if missing_tickers else f"Index calculated for {calc_date}",
        index_level=IndexLevelResponse.model_validate(index_level),
    )


async def _get_previous_level(db: AsyncSession, calc_date: date, index_name: str) -> IndexLevel | None:
    """Get the most recent index level before calc_date."""
    result = await db.execute(
        select(IndexLevel)
        .where(IndexLevel.index_name == index_name, IndexLevel.date < calc_date)
        .order_by(IndexLevel.date.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def _get_price(db: AsyncSession, ticker: str, price_date: date) -> Price | None:
    """Get price for a ticker on a specific date."""
    result = await db.execute(
        select(Price).where(Price.ticker == ticker, Price.date == price_date)
    )
    return result.scalar_one_or_none()


async def _get_previous_price(db: AsyncSession, ticker: str, before_date: date) -> Price | None:
    """Get the most recent price before a given date."""
    result = await db.execute(
        select(Price)
        .where(Price.ticker == ticker, Price.date < before_date)
        .order_by(Price.date.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def _get_fx_rate(db: AsyncSession, from_curr: str, to_curr: str, rate_date: date) -> float | None:
    """Get FX rate for a date, falling back to most recent available."""
    result = await db.execute(
        select(FxRate)
        .where(FxRate.from_currency == from_curr, FxRate.to_currency == to_curr, FxRate.date <= rate_date)
        .order_by(FxRate.date.desc())
        .limit(1)
    )
    fx = result.scalar_one_or_none()
    return float(fx.rate) if fx else None


async def _get_dividend_contribution(
    db: AsyncSession, ticker: str, ex_date: date, prev_close: Decimal
) -> Decimal:
    """Get net dividend yield contribution for NTR calculation."""
    result = await db.execute(
        select(Dividend).where(Dividend.ticker ==
                               ticker, Dividend.ex_date == ex_date)
    )
    dividend = result.scalar_one_or_none()
    if not dividend or prev_close == 0:
        return Decimal("0")

    gross_div = to_decimal(dividend.amount)
    tax_rate = to_decimal(
        dividend.tax_rate) if dividend.tax_rate else to_decimal(DEFAULT_TAX_RATE)
    net_div = gross_div * (Decimal("1") - tax_rate)

    return round_financial(net_div / prev_close)
