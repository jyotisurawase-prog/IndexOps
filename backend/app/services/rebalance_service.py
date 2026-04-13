"""Rebalance Engine.

Reads rebalance configurations and applies constituent/weight changes.
"""

from datetime import date, datetime

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.constituent import Constituent
from app.models.rebalance import Rebalance
from app.utils.logger import logger


async def apply_rebalance(db: AsyncSession, config_content: str, effective_date: date) -> dict:
    """Apply a rebalance from YAML config.

    Expected YAML format:
      effective_date: "2026-04-01"
      changes:
        add:
          - ticker: "NVDA"
            name: "NVIDIA Corp"
            shares: 1000000
            currency: "USD"
        remove:
          - ticker: "INTC"
        weights:
          # If empty, equal-weight is recalculated automatically
    """
    try:
        config = yaml.safe_load(config_content)
    except yaml.YAMLError as e:
        return {"status": "REJECTED", "message": f"Invalid YAML: {e}"}

    errors = []
    changes_applied = []

    # Validate: check for duplicate tickers in add list
    add_list = config.get("changes", {}).get("add", [])
    add_tickers = [a["ticker"].upper() for a in add_list]
    if len(add_tickers) != len(set(add_tickers)):
        return {"status": "REJECTED", "message": "Duplicate tickers in add list"}

    # Process removals
    remove_list = config.get("changes", {}).get("remove", [])
    for removal in remove_list:
        ticker = removal["ticker"].upper()
        result = await db.execute(
            select(Constituent).where(Constituent.ticker ==
                                      ticker, Constituent.active.is_(True))
        )
        constituent = result.scalar_one_or_none()
        if constituent:
            constituent.active = False
            constituent.removed_date = effective_date
            changes_applied.append(f"Removed {ticker}")
        else:
            errors.append(f"Ticker {ticker} not found or already inactive")

    # Process additions
    for addition in add_list:
        ticker = addition["ticker"].upper()
        # Check if already exists and is active
        result = await db.execute(
            select(Constituent).where(Constituent.ticker ==
                                      ticker, Constituent.active.is_(True))
        )
        if result.scalar_one_or_none():
            errors.append(f"Ticker {ticker} already active in index")
            continue

        new_constituent = Constituent(
            ticker=ticker,
            name=addition.get("name", ticker),
            weight=0,  # Will be recalculated
            shares=addition.get("shares", 0),
            currency=addition.get("currency", "USD"),
            active=True,
            added_date=effective_date,
        )
        db.add(new_constituent)
        changes_applied.append(f"Added {ticker}")

    # Recalculate equal weights
    await db.flush()
    result = await db.execute(select(Constituent).where(Constituent.active.is_(True)))
    active = result.scalars().all()
    if active:
        equal_weight = 1.0 / len(active)
        for c in active:
            c.weight = equal_weight
        changes_applied.append(
            f"Recalculated equal weights: {equal_weight:.6f} ({len(active)} constituents)")

    # Validate total weight
    total_weight = sum(float(c.weight) for c in active)
    if abs(total_weight - 1.0) > 0.0001:
        return {"status": "REJECTED", "message": f"Weights don't sum to 1.0 (got {total_weight})"}

    # Record rebalance event
    rebalance = Rebalance(
        effective_date=effective_date,
        description=f"Rebalance: {', '.join(changes_applied)}",
        status="APPLIED",
        applied_at=datetime.utcnow(),
    )
    db.add(rebalance)

    logger.info(f"Rebalance applied for {effective_date}: {changes_applied}")

    return {
        "status": "APPLIED",
        "message": f"Rebalance applied successfully",
        "changes": changes_applied,
        "errors": errors,
        "constituent_count": len(active),
    }
