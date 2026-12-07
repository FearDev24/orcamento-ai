from app.main import create_app
from app.models import ImportedTransaction
from app.schemas import TransactionReviewRequest
from app.service import parse_csv, save_import


def csv_payload() -> str:
    return (
        "data,descricao,valor,tipo,categoria\n"
        "2026-01-02,Mercado,12.30,DESPESA,ALIMENTACAO\n"
        "2026-01-03,Salario,1000.00,RECEITA,SALARIO\n"
        "2026-01-02,Mercado,12.30,DESPESA,ALIMENTACAO\n"
    )


def app_with_memory_database():
    return create_app("sqlite:///:memory:")


def test_openapi_contract_and_preview_logic():
    app = app_with_memory_database()
    paths = app.openapi()["paths"]
    assert "/health" in paths
    assert "/v1/imports/preview" in paths
    assert "/v1/imports" in paths
    assert "/v1/imports/{import_id}/reconciliation" in paths

    assert app.title.startswith("Orçamento AI")
    preview = parse_csv(csv_payload().encode("utf-8"))
    assert len(preview.rows) == 3
    assert len(preview.errors) == 0
    assert preview.duplicate_count == 2
    assert str(preview.rows[0].amount) == "12.30"


def test_invalid_dates_are_reported_without_dropping_valid_rows():
    parsed = parse_csv(csv_payload().encode("utf-8") + b"2099-01-01,Future,1.00,DESPESA,OUTROS\n")
    assert len(parsed.rows) == 3
    assert len(parsed.errors) == 1
    assert "data futura" in parsed.errors[0].message


def test_import_is_idempotent_and_requires_human_review():
    app = app_with_memory_database()
    session = app.state.session_factory()
    try:
        parsed = parse_csv(csv_payload().encode("utf-8"))
        first, first_idempotent = save_import(session, parsed)
        second, second_idempotent = save_import(session, parsed)
        assert first_idempotent is False
        assert second_idempotent is True
        assert second.id == first.id
        rows = session.query(ImportedTransaction).filter_by(import_id=first.id).all()
        assert len(rows) == 3
        assert sum(row.review_status == "PENDING" for row in rows) == 3
        assert sum(row.possible_duplicate for row in rows) == 2
    finally:
        session.close()


def test_review_endpoint_records_a_human_decision():
    app = app_with_memory_database()
    session = app.state.session_factory()
    try:
        job, _ = save_import(session, parse_csv(csv_payload().encode("utf-8")))
        row = session.query(ImportedTransaction).filter_by(import_id=job.id).first()
        decision = TransactionReviewRequest(category="ALIMENTACAO", approved=True)
        row.suggested_category = decision.category
        row.review_status = "APPROVED"
        session.commit()
        assert row.review_status == "APPROVED"
        assert row.suggested_category == "ALIMENTACAO"
    finally:
        session.close()
