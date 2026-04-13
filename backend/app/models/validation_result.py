from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class ValidationResult(Base):
    __tablename__ = "validation_results"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    index_level_id: Mapped[int] = mapped_column(
        Integer, nullable=False, index=True)
    rule_name: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(
        String(10), nullable=False)  # PASS / FAIL / WARN
    message: Mapped[str] = mapped_column(Text, nullable=False)
    affected_ticker: Mapped[str | None] = mapped_column(
        String(10), nullable=True)
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
