from datetime import date, datetime

from sqlalchemy import Date, DateTime, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class IndexLevel(Base):
    __tablename__ = "index_levels"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    index_name: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    level_pr: Mapped[float] = mapped_column(Numeric(15, 6), nullable=False)
    level_ntr: Mapped[float] = mapped_column(Numeric(15, 6), nullable=False)
    daily_return_pr: Mapped[float | None] = mapped_column(
        Numeric(10, 6), nullable=True)
    daily_return_ntr: Mapped[float | None] = mapped_column(
        Numeric(10, 6), nullable=True)
    divisor: Mapped[float] = mapped_column(
        Numeric(18, 8), nullable=False, default=1.0)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="CANDIDATE")
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True)
