from datetime import date, datetime

from sqlalchemy import Date, DateTime, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class Rebalance(Base):
    __tablename__ = "rebalances"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        # PENDING / APPLIED / REJECTED
        String(20), nullable=False, default="PENDING")
    config_file: Mapped[str | None] = mapped_column(String(200), nullable=True)
    applied_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())


class FxRate(Base):
    __tablename__ = "fx_rates"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    from_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    to_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    rate: Mapped[float] = mapped_column(Numeric(12, 6), nullable=False)
    source: Mapped[str] = mapped_column(
        String(50), nullable=False, default="csv")
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())


class Dividend(Base):
    __tablename__ = "dividends"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    ex_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 4), nullable=False)
    currency: Mapped[str] = mapped_column(
        String(3), nullable=False, default="USD")
    tax_rate: Mapped[float] = mapped_column(
        Numeric(5, 4), nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())


class CorporateAction(Base):
    __tablename__ = "corporate_actions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    action_type: Mapped[str] = mapped_column(
        String(30), nullable=False)  # SPLIT, MERGER, SPINOFF
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    ratio_from: Mapped[float] = mapped_column(
        Numeric(10, 4), nullable=True)  # e.g. 1 (from)
    ratio_to: Mapped[float] = mapped_column(
        Numeric(10, 4), nullable=True)  # e.g. 2 (to) -> 2:1 split
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    applied: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())


class JobRun(Base):
    __tablename__ = "job_runs"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    job_name: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(
        # RUNNING / SUCCESS / FAILED
        String(20), nullable=False, default="RUNNING")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    records_processed: Mapped[int | None] = mapped_column(
        Integer, nullable=True)


class PublishDecision(Base):
    __tablename__ = "publish_decisions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    index_level_id: Mapped[int] = mapped_column(Integer, nullable=False)
    # APPROVED / BLOCKED / REVIEW_REQUIRED
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    decided_by: Mapped[str] = mapped_column(
        String(50), nullable=False, default="system")
    decided_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())


class HolidayCalendar(Base):
    __tablename__ = "holiday_calendar"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, unique=True)
    market: Mapped[str] = mapped_column(
        String(10), nullable=False, default="US")
    description: Mapped[str | None] = mapped_column(String(100), nullable=True)
