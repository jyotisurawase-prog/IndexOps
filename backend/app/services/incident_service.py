"""Incident & Audit Service.

CRUD operations for incidents with automatic audit trail logging.
"""

from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.incident import Incident
from app.models.audit_log import AuditLog
from app.schemas.incident import IncidentCreate, IncidentUpdate
from app.utils.constants import INC_OPEN
from app.utils.logger import logger


async def create_incident(db: AsyncSession, data: IncidentCreate) -> Incident:
    """Create a new incident and log the creation in audit trail."""
    incident = Incident(
        severity=data.severity.upper(),
        status=INC_OPEN,
        title=data.title,
        description=data.description,
        impact=data.impact,
        suspected_cause=data.suspected_cause,
        created_by=data.created_by,
    )
    db.add(incident)
    await db.flush()

    # Audit log
    audit = AuditLog(
        entity_type="incident",
        entity_id=incident.id,
        action="CREATE",
        field_changed=None,
        old_value=None,
        new_value=f"Incident created: {data.title}",
        changed_by=data.created_by,
    )
    db.add(audit)

    logger.info(
        f"Incident created: INC-{incident.id:03d} [{data.severity}] {data.title}")
    return incident


async def update_incident(db: AsyncSession, incident_id: int, data: IncidentUpdate) -> Incident:
    """Update an incident and log each field change in audit trail."""
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    update_fields = data.model_dump(exclude_unset=True)

    for field, new_value in update_fields.items():
        old_value = getattr(incident, field)
        if str(old_value) != str(new_value):
            # Log the change
            audit = AuditLog(
                entity_type="incident",
                entity_id=incident_id,
                action="UPDATE",
                field_changed=field,
                old_value=str(old_value) if old_value is not None else None,
                new_value=str(new_value) if new_value is not None else None,
                changed_by="system",
            )
            db.add(audit)

            setattr(incident, field, new_value)

    # If status changed to RESOLVED, set end_time
    if "status" in update_fields and update_fields["status"] == "RESOLVED":
        incident.end_time = datetime.utcnow()

    await db.flush()
    logger.info(
        f"Incident INC-{incident_id:03d} updated: {list(update_fields.keys())}")
    return incident


async def auto_create_incident(
    db: AsyncSession,
    severity: str,
    title: str,
    description: str,
    suspected_cause: str | None = None,
) -> Incident:
    """Auto-create an incident from validation failures."""
    data = IncidentCreate(
        severity=severity,
        title=title,
        description=description,
        suspected_cause=suspected_cause,
        created_by="system-auto",
    )
    return await create_incident(db, data)
