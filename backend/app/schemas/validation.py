from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ValidationResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    index_level_id: int
    rule_name: str
    status: str
    message: str
    affected_ticker: str | None
    checked_at: datetime


class ValidationRunResponse(BaseModel):
    message: str
    total_rules: int
    passed: int
    failed: int
    warnings: int
    results: list[ValidationResultResponse] = []


class PublishDecisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    index_level_id: int
    decision: str
    reason: str | None
    decided_by: str
    decided_at: datetime
