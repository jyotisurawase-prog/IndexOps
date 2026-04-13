from datetime import date

from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.price import Price
from app.schemas.price import PriceResponse, PriceIngestResponse
from app.services.ingestion_service import ingest_prices_csv

router = APIRouter()


@router.post("/ingest", response_model=PriceIngestResponse)
async def ingest_prices(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """Ingest market data from a CSV file."""
    content = await file.read()
    result = await ingest_prices_csv(db, content.decode("utf-8"), source=file.filename or "upload")
    return result


@router.get("/", response_model=list[PriceResponse])
async def get_prices(
    ticker: str | None = Query(None),
    price_date: date | None = Query(None, alias="date"),
    db: AsyncSession = Depends(get_db),
):
    """Get prices with optional ticker and date filters."""
    query = select(Price).order_by(Price.date.desc(), Price.ticker)
    if ticker:
        query = query.where(Price.ticker == ticker.upper())
    if price_date:
        query = query.where(Price.date == price_date)
    result = await db.execute(query.limit(500))
    return result.scalars().all()
