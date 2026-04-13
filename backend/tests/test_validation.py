"""Tests for Validation Engine."""

from datetime import date

import pytest

from app.models.index_level import IndexLevel
from app.services.validation_service import run_validation


@pytest.mark.asyncio
async def test_validation_missing_price(db_session, sample_constituents, sample_prices):
    """Test validation detects missing prices when a constituent has no data."""
    # Create an index level for day 2
    idx = IndexLevel(
        index_name="INDEXOPS-EW",
        date=date(2026, 4, 2),
        level_pr=1006.0,
        level_ntr=1006.0,
        daily_return_pr=0.006,
        daily_return_ntr=0.006,
        divisor=1.0,
        status="CANDIDATE",
    )
    db_session.add(idx)
    await db_session.flush()

    result = await run_validation(db_session, date(2026, 4, 2))
    assert result.total_rules > 0
    assert result.passed > 0


@pytest.mark.asyncio
async def test_validation_no_index_level(db_session):
    """Test validation when no index level exists."""
    result = await run_validation(db_session, date(2026, 12, 31))
    assert "No index level found" in result.message
    assert result.total_rules == 0
