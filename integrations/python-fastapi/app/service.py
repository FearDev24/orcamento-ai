from __future__ import annotations

import csv
import hashlib
import io
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import ImportJob, ImportedTransaction
from .schemas import NormalizedRow, RowIssue


@dataclass(frozen=True)
class ParseResult:
    file_hash: str
    total_rows: int
    rows: list[NormalizedRow]
    errors: list[RowIssue]

    @property
    def duplicate_count(self) -> int:
        counts = Counter(row.fingerprint for row in self.rows)
        return sum(1 for row in self.rows if counts[row.fingerprint] > 1)


ALIASES = {
    "date": "date",
    "data": "date",
    "transaction_date": "date",
    "descricao": "description",
    "description": "description",
    "historico": "description",
    "valor": "amount",
    "value": "amount",
    "amount": "amount",
    "tipo": "direction",
    "type": "direction",
    "natureza": "direction",
    "categoria": "category",
    "category": "category",
    "id": "external_id",
    "external_id": "external_id",
}


def _key(value: str) -> str:
    return "".join(value.strip().lower().replace("-", "_").split())


def _parse_date(value: str) -> date:
    value = value.strip()
    for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value, pattern).date()
        except ValueError:
            continue
    raise ValueError("data inválida; use YYYY-MM-DD ou DD/MM/YYYY")


def _parse_amount(value: str) -> tuple[Decimal, str | None]:
    raw = value.strip().replace("R$", "").replace(" ", "")
    if not raw:
        raise ValueError("valor obrigatório")
    if "," in raw and "." in raw:
        raw = raw.replace(".", "").replace(",", ".") if raw.rfind(",") > raw.rfind(".") else raw.replace(",", "")
    else:
        raw = raw.replace(",", ".")
    try:
        parsed = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError("valor inválido") from exc
    if parsed == 0:
        raise ValueError("valor deve ser diferente de zero")
    if abs(parsed).as_tuple().exponent < -2:
        raise ValueError("valor deve ter no máximo duas casas decimais")
    direction = "RECEITA" if parsed > 0 else "DESPESA"
    amount = abs(parsed).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return amount, direction


def _direction(value: str | None, inferred: str) -> str:
    if not value or not value.strip():
        return inferred
    normalized = value.strip().upper()
    if normalized in {"RECEITA", "CREDITO", "CRÉDITO", "INCOME", "CREDIT"}:
        return "RECEITA"
    if normalized in {"DESPESA", "DEBITO", "DÉBITO", "EXPENSE", "DEBIT"}:
        return "DESPESA"
    raise ValueError("tipo deve ser RECEITA ou DESPESA")


def _category(description: str, supplied: str | None) -> str:
    if supplied and supplied.strip():
        return supplied.strip().upper()[:64]
    text = description.casefold()
    rules = {
        "ALIMENTACAO": ("mercado", "supermercado", "restaurante", "ifood", "padaria"),
        "TRANSPORTE": ("uber", "gasolina", "combustivel", "combustível", "99 "),
        "MORADIA": ("aluguel", "condominio", "condomínio", "luz", "energia", "agua", "água"),
        "SALARIO": ("salario", "salário", "folha", "pro labore", "pró-labore"),
    }
    for category, terms in rules.items():
        if any(term in text for term in terms):
            return category
    return "PENDENTE_REVISAO"


def parse_csv(payload: bytes) -> ParseResult:
    file_hash = hashlib.sha256(payload).hexdigest()
    try:
        text = payload.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ParseResult(file_hash, 0, [], [RowIssue(row=0, message="CSV deve estar em UTF-8")])

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return ParseResult(file_hash, 0, [], [RowIssue(row=0, message="CSV sem cabeçalho")])
    mapped_headers = {_key(header): header for header in reader.fieldnames if header}
    normalized_headers = {ALIASES.get(key, key): raw for key, raw in mapped_headers.items()}
    required = {"date", "description", "amount"}
    missing = sorted(required - normalized_headers.keys())
    if missing:
        return ParseResult(file_hash, 0, [], [RowIssue(row=1, message=f"colunas ausentes: {', '.join(missing)}")])

    rows: list[NormalizedRow] = []
    errors: list[RowIssue] = []
    total = 0
    for row_number, raw in enumerate(reader, start=2):
        total += 1
        try:
            def value(name: str) -> str:
                header = normalized_headers.get(name)
                return (raw.get(header, "") if header else "").strip()

            description = value("description")
            if not description:
                raise ValueError("descrição obrigatória")
            if len(description) > 160:
                raise ValueError("descrição excede 160 caracteres")
            occurred_on = _parse_date(value("date"))
            if occurred_on > date.today():
                raise ValueError("data futura não permitida")
            amount, inferred_direction = _parse_amount(value("amount"))
            direction = _direction(value("direction"), inferred_direction)
            category = _category(description, value("category"))
            fingerprint_source = "|".join(
                (value("external_id") or "", occurred_on.isoformat(), description.casefold(), str(amount), direction)
            )
            fingerprint = hashlib.sha256(fingerprint_source.encode("utf-8")).hexdigest()
            rows.append(
                NormalizedRow(
                    row=row_number,
                    occurred_on=occurred_on,
                    description=description,
                    amount=amount,
                    direction=direction,
                    suggested_category=category,
                    fingerprint=fingerprint,
                )
            )
        except ValueError as exc:
            errors.append(RowIssue(row=row_number, message=str(exc)))
    duplicate_fingerprints = {fingerprint for fingerprint, count in Counter(row.fingerprint for row in rows).items() if count > 1}
    rows = [row.model_copy(update={"possible_duplicate": row.fingerprint in duplicate_fingerprints}) for row in rows]
    return ParseResult(file_hash, total, rows, errors)


def save_import(session: Session, parsed: ParseResult) -> tuple[ImportJob, bool]:
    existing = session.scalar(select(ImportJob).where(ImportJob.file_hash == parsed.file_hash))
    if existing:
        return existing, True

    existing_fingerprints = set(session.scalars(select(ImportedTransaction.fingerprint)).all())
    job = ImportJob(
        file_hash=parsed.file_hash,
        status="PENDING_REVIEW",
        total_rows=parsed.total_rows,
        valid_rows=len(parsed.rows),
        error_rows=len(parsed.errors),
        error_summary=json.dumps([issue.model_dump() for issue in parsed.errors], ensure_ascii=False),
    )
    session.add(job)
    session.flush()
    for row in parsed.rows:
        session.add(
            ImportedTransaction(
                import_id=job.id,
                source_row=row.row,
                occurred_on=row.occurred_on,
                description=row.description,
                amount=row.amount,
                direction=row.direction,
                suggested_category=row.suggested_category,
                review_status="PENDING",
                fingerprint=row.fingerprint,
                possible_duplicate=row.possible_duplicate or row.fingerprint in existing_fingerprints,
            )
        )
    session.commit()
    session.refresh(job)
    return job, False


def errors_for(job: ImportJob) -> list[RowIssue]:
    return [RowIssue.model_validate(item) for item in json.loads(job.error_summary or "[]")]
