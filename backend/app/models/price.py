from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class Price(Base):
    __tablename__ = "prices"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    open: Mapped[float] = mapped_column(Numeric(12, 4), nullable=True)
    high: Mapped[float] = mapped_column(Numeric(12, 4), nullable=True)
    low: Mapped[float] = mapped_column(Numeric(12, 4), nullable=True)
    close: Mapped[float] = mapped_column(Numeric(12, 4), nullable=False)
    volume: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    source: Mapped[str] = mapped_column(
        String(50), nullable=False, default="csv")
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
    is_stale: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False)

    __table_args__ = (
        # Unique constraint: one price per ticker per date
        {"schema": None},
    )


class RawPrice(Base):
    __tablename__ = "raw_prices"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    open: Mapped[str | None] = mapped_column(String(50), nullable=True)
    high: Mapped[str | None] = mapped_column(String(50), nullable=True)
    low: Mapped[str | None] = mapped_column(String(50), nullable=True)
    close: Mapped[str | None] = mapped_column(String(50), nullable=True)
    volume: Mapped[str | None] = mapped_column(String(50), nullable=True)
    source: Mapped[str] = mapped_column(
        String(50), nullable=False, default="csv")
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
