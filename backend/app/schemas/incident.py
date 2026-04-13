from datetime import datetime

from pydantic import BaseModel, ConfigDict


class IncidentBase(BaseModel):
    severity: str
    title: str
    description: str | None = None
    impact: str | None = None
    suspected_cause: str | None = None


class IncidentCreate(IncidentBase):
    created_by: str = "manual"


class IncidentUpdate(BaseModel):
    severity: str | None = None
    status: str | None = None
    title: str | None = None
    description: str | None = None
    impact: str | None = None
    suspected_cause: str | None = None
    mitigation: str | None = None
    resolution: str | None = None
    rca_notes: str | None = None


class IncidentResponse(IncidentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    start_time: datetime
    end_time: datetime | None
    mitigation: str | None
    resolution: str | None
    rca_notes: str | None
    created_by: str
    created_at: datetime
    updated_at: datetime


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entity_type: str
    entity_id: int
    action: str
    field_changed: str | None
    old_value: str | None
    new_value: str | None
    changed_by: str
    changed_at: datetime
