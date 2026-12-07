# Python/FastAPI statement importer

This is a complementary service for `orcamento-ai`. It does not replace the Java/Spring Boot financial core and does not call a paid AI API.

## What is implemented

- CSV preview with UTF-8 validation and column aliases;
- date and amount validation;
- `Decimal` normalization to two decimal places;
- deterministic category suggestions with human review status;
- duplicate candidates using transaction fingerprints;
- idempotent import by SHA-256 file hash;
- reconciliation report with invalid rows and pending review;
- versioned FastAPI routes and generated OpenAPI documentation;
- SQLite by default for local demos and PostgreSQL through Docker Compose.

## Local run

Requires Python 3.11+.

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python -m pip install -e ".[test]"
.\\.venv\\Scripts\\python -m pytest
.\\.venv\\Scripts\\python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the OpenAPI UI.

The recorded local validation uses the service layer, SQLite persistence and the generated
OpenAPI contract. The sandbox's Python 3.14/HTTP-client combination did not complete a
`TestClient` request, so live HTTP calls remain a manual follow-up rather than a claimed test.

## Example CSV

```csv
data,descricao,valor,tipo,categoria
2026-01-02,Mercado,12.30,DESPESA,ALIMENTACAO
2026-01-03,Salario,1000.00,RECEITA,SALARIO
```

Use only fictitious data in local demonstrations. The importer intentionally leaves transactions as `PENDING` until a human reviews the suggested category. Integration with the Java service must use a versioned DTO and keep balance and posting rules in the Java domain.

## PostgreSQL demo

```powershell
docker compose up --build
```

The image installs the optional PostgreSQL driver required by the compose URL. The compose file
is for development only; it contains a development password and must not be used as a production secret.
