from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class ImportJob(Base):
    __tablename__ = "import_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    file_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(32), default="PENDING_REVIEW")
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    total_rows: Mapped[int] = mapped_column(Integer, default=0)
    valid_rows: Mapped[int] = mapped_column(Integer, default=0)
    error_rows: Mapped[int] = mapped_column(Integer, default=0)
    error_summary: Mapped[str] = mapped_column(Text, default="[]")

    transactions: Mapped[list[ImportedTransaction]] = relationship(
        back_populates="job", cascade="all, delete-orphan"
    )


class ImportedTransaction(Base):
    __tablename__ = "imported_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    import_id: Mapped[str] = mapped_column(ForeignKey("import_jobs.id"), index=True)
    source_row: Mapped[int] = mapped_column(Integer)
    occurred_on: Mapped[date] = mapped_column(Date)
    description: Mapped[str] = mapped_column(String(160))
    amount: Mapped[Decimal] = mapped_column(Numeric(19, 2))
    direction: Mapped[str] = mapped_column(String(16))
    suggested_category: Mapped[str] = mapped_column(String(64))
    review_status: Mapped[str] = mapped_column(String(24), default="PENDING")
    fingerprint: Mapped[str] = mapped_column(String(64), index=True)
    possible_duplicate: Mapped[bool] = mapped_column(Boolean, default=False)

    job: Mapped[ImportJob] = relationship(back_populates="transactions")
