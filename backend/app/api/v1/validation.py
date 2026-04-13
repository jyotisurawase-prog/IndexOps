from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.validation_result import ValidationResult
from app.schemas.validation import ValidationResultResponse, ValidationRunResponse
from app.services.validation_service import run_validation

router = APIRouter()


@router.post("/run", response_model=ValidationRunResponse)
async def run_validation_checks(
    calc_date: date = Query(..., alias="date"),
    db: AsyncSession = Depends(get_db),
):
    """Run all validation rules for a given date's index calculation."""
    result = await run_validation(db, calc_date)
    return result


@router.get("/results", response_model=list[ValidationResultResponse])
async def get_validation_results(
    calc_date: date | None = Query(None, alias="date"),
    status: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get validation results with optional filters."""
    query = select(ValidationResult).order_by(
        ValidationResult.checked_at.desc())
    if status:
        query = query.where(ValidationResult.status == status.upper())
    result = await db.execute(query.limit(500))
    return result.scalars().all()
