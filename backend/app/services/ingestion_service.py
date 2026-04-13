"""Market Data Ingestion Service.

Reads CSV files, validates schema, normalizes data, and stores raw + cleaned records.
"""

import io
from datetime import datetime

import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.price import Price, RawPrice
from app.models.rebalance import FxRate
from app.schemas.price import PriceIngestResponse
from app.utils.logger import logger


async def ingest_prices_csv(db: AsyncSession, csv_content: str, source: str = "csv") -> PriceIngestResponse:
    """Ingest prices from CSV content string.

    Expected CSV columns: ticker, date, open, high, low, close, volume
    """
    errors: list[str] = []
    records_inserted = 0

    try:
        df = pd.read_csv(io.StringIO(csv_content))
    except Exception as e:
        return PriceIngestResponse(message=f"Failed to parse CSV: {e}", records_inserted=0, errors=[str(e)])

    # Validate required columns
    required_cols = {"ticker", "date", "close"}
    missing = required_cols - set(df.columns.str.lower())
    if missing:
        return PriceIngestResponse(
            message=f"Missing required columns: {missing}",
            records_inserted=0,
            errors=[f"Missing columns: {missing}"],
        )

    # Normalize column names to lowercase
    df.columns = df.columns.str.lower().str.strip()

    for idx, row in df.iterrows():
        try:
            ticker = str(row["ticker"]).strip().upper()
            price_date = pd.to_datetime(row["date"]).date()

            # Store raw record (as-is from source)
            raw = RawPrice(
                ticker=ticker,
                date=price_date,
                open=str(row.get("open", "")),
                high=str(row.get("high", "")),
                low=str(row.get("low", "")),
                close=str(row.get("close", "")),
                volume=str(row.get("volume", "")),
                source=source,
            )
            db.add(raw)

            # Check for duplicate (same ticker + date)
            existing = await db.execute(
                select(Price).where(Price.ticker ==
                                    ticker, Price.date == price_date)
            )
            if existing.scalar_one_or_none():
                errors.append(
                    f"Row {idx}: Duplicate {ticker} on {price_date}, skipped")
                continue

            # Store cleaned record
            price = Price(
                ticker=ticker,
                date=price_date,
                open=float(row["open"]) if pd.notna(row.get("open")) else None,
                high=float(row["high"]) if pd.notna(row.get("high")) else None,
                low=float(row["low"]) if pd.notna(row.get("low")) else None,
                close=float(row["close"]),
                volume=int(row["volume"]) if pd.notna(
                    row.get("volume")) else None,
                source=source,
                is_stale=False,
            )
            db.add(price)
            records_inserted += 1

        except Exception as e:
            errors.append(f"Row {idx}: {e}")
            logger.warning(f"Ingestion error at row {idx}: {e}")

    logger.info(
        f"Ingested {records_inserted} prices from {source}, {len(errors)} errors")

    return PriceIngestResponse(
        message=f"Successfully ingested {records_inserted} records",
        records_inserted=records_inserted,
        errors=errors,
    )


async def ingest_fx_rates_csv(db: AsyncSession, csv_content: str, source: str = "csv") -> dict:
    """Ingest FX rates from CSV.

    Expected columns: from_currency, to_currency, date, rate
    """
    try:
        df = pd.read_csv(io.StringIO(csv_content))
    except Exception as e:
        return {"message": f"Failed to parse CSV: {e}", "records_inserted": 0}

    df.columns = df.columns.str.lower().str.strip()
    records_inserted = 0

    for _, row in df.iterrows():
        try:
            fx = FxRate(
                from_currency=str(row["from_currency"]).strip().upper(),
                to_currency=str(row["to_currency"]).strip().upper(),
                date=pd.to_datetime(row["date"]).date(),
                rate=float(row["rate"]),
                source=source,
            )
            db.add(fx)
            records_inserted += 1
        except Exception as e:
            logger.warning(f"FX ingestion error: {e}")

    return {"message": f"Ingested {records_inserted} FX rates", "records_inserted": records_inserted}
