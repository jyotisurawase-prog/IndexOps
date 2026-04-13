from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class IndexLevelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    index_name: str
    date: date
    level_pr: float
    level_ntr: float
    daily_return_pr: float | None
    daily_return_ntr: float | None
    divisor: float
    status: str
    calculated_at: datetime
    published_at: datetime | None


class IndexCalculateRequest(BaseModel):
    date: date
    index_name: str = "INDEXOPS-EW"


class IndexCalculateResponse(BaseModel):
    message: str
    index_level: IndexLevelResponse | None = None
