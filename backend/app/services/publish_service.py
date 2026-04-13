"""Publish Gate Service.

Decides if an index level can be published based on validation results.
If FAIL → BLOCKED + auto-incident.
If all PASS → APPROVED → mark FINAL.
If WARN only → REVIEW_REQUIRED (manual approval needed).
"""

from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.index_level import IndexLevel
from app.models.rebalance import PublishDecision
from app.models.validation_result import ValidationResult
from app.schemas.validation import PublishDecisionResponse
from app.services.incident_service import auto_create_incident
from app.utils.constants import (
    INDEX_NAME, DECISION_APPROVED, DECISION_BLOCKED, DECISION_REVIEW,
    STATUS_FINAL, STATUS_BLOCKED, SEVERITY_P2, VAL_FAIL, VAL_WARN,
)
from app.utils.logger import logger


async def evaluate_publish(
    db: AsyncSession, calc_date: date, index_name: str = INDEX_NAME
) -> PublishDecisionResponse:
    """Evaluate whether index level for a date can be published."""
    # Get the index level
    result = await db.execute(
        select(IndexLevel).where(IndexLevel.index_name ==
                                 index_name, IndexLevel.date == calc_date)
    )
    index_level = result.scalar_one_or_none()

    if not index_level:
        raise ValueError(f"No index level found for {calc_date}")

    # Get validation results
    val_result = await db.execute(
        select(ValidationResult).where(
            ValidationResult.index_level_id == index_level.id)
    )
    validations = val_result.scalars().all()

    if not validations:
        # No validations run yet → block
        decision = DECISION_BLOCKED
        reason = "No validation results found. Run validation first."
    else:
        failures = [v for v in validations if v.status == VAL_FAIL]
        warnings = [v for v in validations if v.status == VAL_WARN]

        if failures:
            decision = DECISION_BLOCKED
            fail_rules = ", ".join(
                set(f"{v.rule_name}({v.affected_ticker or 'index'})" for v in failures))
            reason = f"Blocked due to {len(failures)} validation failure(s): {fail_rules}"

            # Auto-create incident
            await auto_create_incident(
                db,
                severity=SEVERITY_P2,
                title=f"Publish blocked for {index_name} on {calc_date}",
                description=reason,
                suspected_cause=fail_rules,
            )

            index_level.status = STATUS_BLOCKED
            logger.warning(
                f"Publish BLOCKED for {index_name} {calc_date}: {reason}")

        elif warnings:
            decision = DECISION_REVIEW
            warn_rules = ", ".join(set(v.rule_name for v in warnings))
            reason = f"Review required: {len(warnings)} warning(s): {warn_rules}"
            logger.info(
                f"Publish REVIEW_REQUIRED for {index_name} {calc_date}: {reason}")

        else:
            decision = DECISION_APPROVED
            reason = "All validations passed"
            index_level.status = STATUS_FINAL
            index_level.published_at = datetime.utcnow()
            logger.info(f"Publish APPROVED for {index_name} {calc_date}")

    # Store decision
    pub_decision = PublishDecision(
        index_level_id=index_level.id,
        decision=decision,
        reason=reason,
        decided_by="system",
    )
    db.add(pub_decision)
    await db.flush()

    return PublishDecisionResponse.model_validate(pub_decision)


async def approve_publish(
    db: AsyncSession, calc_date: date, approved_by: str, index_name: str = INDEX_NAME
) -> PublishDecisionResponse:
    """Manually approve publication (override for REVIEW_REQUIRED)."""
    result = await db.execute(
        select(IndexLevel).where(IndexLevel.index_name ==
                                 index_name, IndexLevel.date == calc_date)
    )
    index_level = result.scalar_one_or_none()

    if not index_level:
        raise ValueError(f"No index level found for {calc_date}")

    index_level.status = STATUS_FINAL
    index_level.published_at = datetime.utcnow()

    pub_decision = PublishDecision(
        index_level_id=index_level.id,
        decision=DECISION_APPROVED,
        reason=f"Manually approved by {approved_by}",
        decided_by=approved_by,
    )
    db.add(pub_decision)
    await db.flush()

    logger.info(
        f"Publish manually approved for {index_name} {calc_date} by {approved_by}")
    return PublishDecisionResponse.model_validate(pub_decision)
