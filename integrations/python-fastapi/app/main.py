from __future__ import annotations

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import database_url
from .db import Base, make_engine, make_session_factory, session_dependency
from .models import ImportJob, ImportedTransaction
from .schemas import (
    ImportDetails,
    ImportResponse,
    PreviewResponse,
    ReconciliationItem,
    ReconciliationResponse,
    TransactionReviewRequest,
)
from .service import errors_for, parse_csv, save_import


def create_app(db_url: str | None = None) -> FastAPI:
    app = FastAPI(
        title="Orçamento AI — Statement Importer",
        version="0.1.0",
        description="CSV normalization and reconciliation boundary; Java remains the financial source of truth.",
    )
    engine = make_engine(db_url or database_url())
    Base.metadata.create_all(engine)
    app.state.session_factory = make_session_factory(engine)

    def get_session(request: Request):
        yield from session_dependency(request.app.state.session_factory)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "statement-importer", "version": app.version}

    @app.post("/v1/imports/preview", response_model=PreviewResponse)
    async def preview(file: UploadFile = File(...)):
        parsed = parse_csv(await file.read())
        return PreviewResponse(
            file_hash=parsed.file_hash,
            total_rows=parsed.total_rows,
            valid_rows=len(parsed.rows),
            error_rows=len(parsed.errors),
            possible_duplicates=parsed.duplicate_count,
            errors=parsed.errors,
            rows=parsed.rows,
        )

    @app.post("/v1/imports", response_model=ImportResponse, status_code=status.HTTP_201_CREATED)
    async def create_import(file: UploadFile = File(...), session: Session = Depends(get_session)):
        parsed = parse_csv(await file.read())
        job, idempotent = save_import(session, parsed)
        return ImportResponse(
            import_id=job.id,
            file_hash=job.file_hash,
            status=job.status,
            idempotent=idempotent,
            total_rows=job.total_rows,
            valid_rows=job.valid_rows,
            error_rows=job.error_rows,
        )

    @app.get("/v1/imports/{import_id}", response_model=ImportDetails)
    def get_import(import_id: str, session: Session = Depends(get_session)):
        job = session.get(ImportJob, import_id)
        if not job:
            raise HTTPException(status_code=404, detail="importação não encontrada")
        return ImportDetails(
            import_id=job.id,
            file_hash=job.file_hash,
            status=job.status,
            received_at=job.received_at,
            total_rows=job.total_rows,
            valid_rows=job.valid_rows,
            error_rows=job.error_rows,
            errors=errors_for(job),
        )

    @app.get("/v1/imports/{import_id}/reconciliation", response_model=ReconciliationResponse)
    def reconciliation(import_id: str, session: Session = Depends(get_session)):
        job = session.get(ImportJob, import_id)
        if not job:
            raise HTTPException(status_code=404, detail="importação não encontrada")
        rows = session.scalars(
            select(ImportedTransaction)
            .where(ImportedTransaction.import_id == import_id)
            .order_by(ImportedTransaction.source_row)
        ).all()
        items = [
            ReconciliationItem(
                transaction_id=row.id,
                source_row=row.source_row,
                occurred_on=row.occurred_on,
                description=row.description,
                amount=row.amount,
                direction=row.direction,
                suggested_category=row.suggested_category,
                review_status=row.review_status,
                possible_duplicate=row.possible_duplicate,
            )
            for row in rows
        ]
        return ReconciliationResponse(
            import_id=import_id,
            pending_review=sum(item.review_status == "PENDING" for item in items),
            possible_duplicates=sum(item.possible_duplicate for item in items),
            items=items,
        )

    @app.patch("/v1/imports/{import_id}/transactions/{transaction_id}", response_model=ReconciliationItem)
    def review_transaction(
        import_id: str,
        transaction_id: int,
        payload: TransactionReviewRequest,
        session: Session = Depends(get_session),
    ):
        row = session.scalar(
            select(ImportedTransaction).where(
                ImportedTransaction.id == transaction_id,
                ImportedTransaction.import_id == import_id,
            )
        )
        if not row:
            raise HTTPException(status_code=404, detail="transação importada não encontrada")
        row.suggested_category = payload.category.strip().upper()
        row.review_status = "APPROVED" if payload.approved else "PENDING"
        session.commit()
        session.refresh(row)
        return ReconciliationItem(
            transaction_id=row.id,
            source_row=row.source_row,
            occurred_on=row.occurred_on,
            description=row.description,
            amount=row.amount,
            direction=row.direction,
            suggested_category=row.suggested_category,
            review_status=row.review_status,
            possible_duplicate=row.possible_duplicate,
        )

    return app


app = create_app()
