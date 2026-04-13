"""Tests for Index Calculation Engine."""

from datetime import date
from decimal import Decimal

import pytest

from app.services.calculation_service import calculate_index_level
from app.utils.decimal_utils import to_decimal, round_financial, calculate_return


class TestDecimalUtils:
    def test_to_decimal(self):
        assert to_decimal(100) == Decimal("100")
        assert to_decimal(100.5) == Decimal("100.5")
        assert to_decimal("100.5") == Decimal("100.5")
        assert to_decimal(None) == Decimal("0")

    def test_round_financial(self):
        assert round_financial(Decimal("1.123456789"),
                               6) == Decimal("1.123457")
        assert round_financial(Decimal("1.5"), 0) == Decimal("2")

    def test_calculate_return(self):
        ret = calculate_return(Decimal("105"), Decimal("100"))
        assert ret == Decimal("0.050000")

        ret = calculate_return(Decimal("95"), Decimal("100"))
        assert ret == Decimal("-0.050000")

        # Zero previous price
        ret = calculate_return(Decimal("100"), Decimal("0"))
        assert ret == Decimal("0")


@pytest.mark.asyncio
async def test_calculate_index_level(db_session, sample_constituents, sample_prices):
    """Test index calculation with known values.

    Day 1 (2026-04-01): base prices (first day, no previous level → base = 1000)
    Day 2 (2026-04-02): prices change
      AAPL: 200 → 205  return = +2.5%
      MSFT: 400 → 408  return = +2.0%
      GOOGL: 175 → 172  return = -1.714%
      AMZN: 190 → 195  return = +2.632%
      TSLA: 250 → 245  return = -2.0%
      Average return = (0.025 + 0.02 + (-0.01714) + 0.02632 + (-0.02)) / 5
                     = 0.03418 / 5
                     = 0.006836 (approx 0.68%)
      Expected PR level ≈ 1000 × 1.006836 = 1006.836
    """
    # First calculate day 1 (establishes base)
    result1 = await calculate_index_level(db_session, date(2026, 4, 1))
    assert result1.index_level is not None
    assert result1.index_level.level_pr == 1000.0  # Base level, no previous

    # Calculate day 2
    result2 = await calculate_index_level(db_session, date(2026, 4, 2))
    assert result2.index_level is not None

    # Verify the level is in expected range
    level = result2.index_level.level_pr
    assert 1005 < level < 1010, f"Expected PR level ~1006.8, got {level}"
    assert result2.index_level.status == "CANDIDATE"


@pytest.mark.asyncio
async def test_calculate_no_prices(db_session, sample_constituents):
    """Test calculation when no prices exist."""
    result = await calculate_index_level(db_session, date(2026, 5, 1))
    assert "No valid prices" in result.message or "Missing" in result.message
