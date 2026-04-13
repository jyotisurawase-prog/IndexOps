from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.incident import Incident
from app.models.audit_log import AuditLog
from app.schemas.incident import IncidentCreate, IncidentUpdate, IncidentResponse, AuditLogResponse
from app.services.incident_service import create_incident, update_incident

router = APIRouter()


@router.get("/", response_model=list[IncidentResponse])
async def list_incidents(
    status: str | None = Query(None),
    severity: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """List incidents with optional status and severity filters."""
    query = select(Incident).order_by(Incident.created_at.desc())
    if status:
        query = query.where(Incident.status == status.upper())
    if severity:
        query = query.where(Incident.severity == severity.upper())
    result = await db.execute(query.limit(100))
    return result.scalars().all()


@router.post("/", response_model=IncidentResponse, status_code=201)
async def create_new_incident(incident: IncidentCreate, db: AsyncSession = Depends(get_db)):
    """Create a new incident."""
    return await create_incident(db, incident)


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(incident_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single incident by ID."""
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.patch("/{incident_id}", response_model=IncidentResponse)
async def update_existing_incident(
    incident_id: int,
    update: IncidentUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update an existing incident."""
    return await update_incident(db, incident_id, update)


@router.get("/{incident_id}/audit", response_model=list[AuditLogResponse])
async def get_incident_audit(incident_id: int, db: AsyncSession = Depends(get_db)):
    """Get audit trail for an incident."""
    query = (
        select(AuditLog)
        .where(AuditLog.entity_type == "incident", AuditLog.entity_id == incident_id)
        .order_by(AuditLog.changed_at.desc())
    )
    result = await db.execute(query)
    return result.scalars().all()
