from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Direction = Literal["RECEITA", "DESPESA"]
ReviewStatus = Literal["PENDING", "APPROVED"]


class RowIssue(BaseModel):
    row: int
    message: str


class NormalizedRow(BaseModel):
    row: int
    occurred_on: date
    description: str
    amount: Decimal
    direction: Direction
    suggested_category: str
    fingerprint: str
    possible_duplicate: bool = False


class PreviewResponse(BaseModel):
    file_hash: str
    total_rows: int
    valid_rows: int
    error_rows: int
    possible_duplicates: int
    errors: list[RowIssue]
    rows: list[NormalizedRow]


class ImportResponse(BaseModel):
    import_id: str
    file_hash: str
    status: str
    idempotent: bool
    total_rows: int
    valid_rows: int
    error_rows: int


class ImportDetails(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    import_id: str
    file_hash: str
    status: str
    received_at: datetime
    total_rows: int
    valid_rows: int
    error_rows: int
    errors: list[RowIssue]


class ReconciliationItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    transaction_id: int
    source_row: int
    occurred_on: date
    description: str
    amount: Decimal
    direction: Direction
    suggested_category: str
    review_status: ReviewStatus
    possible_duplicate: bool


class ReconciliationResponse(BaseModel):
    import_id: str
    pending_review: int
    possible_duplicates: int
    items: list[ReconciliationItem]


class TransactionReviewRequest(BaseModel):
    category: str = Field(min_length=1, max_length=64)
    approved: bool = True
