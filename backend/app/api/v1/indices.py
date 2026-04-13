from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.index_level import IndexLevel
from app.schemas.index import IndexLevelResponse, IndexCalculateRequest, IndexCalculateResponse
from app.services.calculation_service import calculate_index_level

router = APIRouter()


@router.post("/calculate", response_model=IndexCalculateResponse)
async def calculate_index(request: IndexCalculateRequest, db: AsyncSession = Depends(get_db)):
    """Calculate index level for a given date."""
    result = await calculate_index_level(db, request.date, request.index_name)
    return result


@router.get("/levels", response_model=list[IndexLevelResponse])
async def get_index_levels(
    index_name: str | None = Query(None),
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    db: AsyncSession = Depends(get_db),
):
    """Get historical index levels with optional filters."""
    query = select(IndexLevel).order_by(IndexLevel.date.desc())
    if index_name:
        query = query.where(IndexLevel.index_name == index_name)
    if from_date:
        query = query.where(IndexLevel.date >= from_date)
    if to_date:
        query = query.where(IndexLevel.date <= to_date)
    result = await db.execute(query.limit(500))
    return result.scalars().all()


@router.get("/latest", response_model=IndexLevelResponse | None)
async def get_latest_index_level(
    index_name: str = Query(default="INDEXOPS-EW"),
    db: AsyncSession = Depends(get_db),
):
    """Get the most recent index level."""
    query = (
        select(IndexLevel)
        .where(IndexLevel.index_name == index_name)
        .order_by(IndexLevel.date.desc())
        .limit(1)
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()
