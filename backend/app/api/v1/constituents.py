from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.constituent import Constituent
from app.schemas.price import PriceResponse

router = APIRouter()


@router.get("/")
async def get_constituents(
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db),
):
    """Get all constituents, optionally filtered to active only."""
    query = select(Constituent).order_by(Constituent.ticker)
    if active_only:
        query = query.where(Constituent.active.is_(True))
    result = await db.execute(query)
    constituents = result.scalars().all()
    return [
        {
            "id": c.id,
            "ticker": c.ticker,
            "name": c.name,
            "weight": float(c.weight),
            "shares": float(c.shares),
            "currency": c.currency,
            "active": c.active,
            "added_date": c.added_date.isoformat(),
            "removed_date": c.removed_date.isoformat() if c.removed_date else None,
        }
        for c in constituents
    ]
