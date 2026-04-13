from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.rebalance import PublishDecision
from app.schemas.validation import PublishDecisionResponse
from app.services.publish_service import evaluate_publish, approve_publish

router = APIRouter()


@router.post("/evaluate", response_model=PublishDecisionResponse)
async def evaluate_publish_gate(
    calc_date: date = Query(..., alias="date"),
    db: AsyncSession = Depends(get_db),
):
    """Evaluate if index level for a date can be published."""
    return await evaluate_publish(db, calc_date)


@router.post("/approve", response_model=PublishDecisionResponse)
async def manual_approve(
    calc_date: date = Query(..., alias="date"),
    approved_by: str = Query(default="admin"),
    db: AsyncSession = Depends(get_db),
):
    """Manually approve publication (override for REVIEW_REQUIRED)."""
    return await approve_publish(db, calc_date, approved_by)


@router.get("/decisions", response_model=list[PublishDecisionResponse])
async def get_publish_decisions(db: AsyncSession = Depends(get_db)):
    """Get all publish decisions."""
    query = select(PublishDecision).order_by(
        PublishDecision.decided_at.desc()).limit(100)
    result = await db.execute(query)
    return result.scalars().all()
