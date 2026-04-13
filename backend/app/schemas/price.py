from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class PriceBase(BaseModel):
    ticker: str
    date: date
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float
    volume: int | None = None


class PriceCreate(PriceBase):
    source: str = "csv"


class PriceResponse(PriceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    ingested_at: datetime
    is_stale: bool


class PriceIngestResponse(BaseModel):
    message: str
    records_inserted: int
    errors: list[str] = []
