# Testing

## Automated tests

Run:

```powershell
.\mvnw.cmd test
```

`TransacaoServiceTest` verifies:

- two-decimal monetary precision;
- defaulting an omitted date to today;
- balance calculation with income and expense;
- rejection of values with more than two decimal places;
- rejection of future dates;
- rejection of missing required fields.

These tests use a Spring Data JPA slice and do not need Ollama or audio binaries.

## Manual smoke checks

With Java 21 and the app running:

```powershell
curl.exe -X POST http://localhost:8080/transacoes `
  -H "Content-Type: application/json" `
  -d '{"descricao":"Mercado","valor":45.90,"tipo":"DESPESA","categoria":"ALIMENTACAO"}'

curl.exe http://localhost:8080/transacoes/saldo
```

Also check invalid amount, missing category and a future date. A valid response must not expose stack traces or exception details.

## Audit result

On 2026-12-07 the official Maven wrapper was executed with JDK 21.0.11 and an isolated H2 path:

```text
Tests run: 8, Failures: 0, Errors: 0, Skipped: 0
BUILD SUCCESS
```

The suite includes replay and conflicting-payload checks for the idempotency key. The initial Java 21 run did not exit because a local Surefire configuration referenced an undefined `mockito.version` in its `-javaagent` path. Defining the managed Mockito version (`5.23.0`) fixed the fork/pipe failure. The isolated command used `ORCAMENTO_DB_PATH=target/audit-full-db/orcamento` and `ORCAMENTO_DDL_AUTO=create-drop`, so it did not touch `data/orcamento.mv.db`.

The same source also passed a compatibility run with JDK 17 using `--release 17`. The official evidence for the project is the Java 21 run above; no Ollama or audio binary was required by the automated suite. HTTP smoke tests and audio execution remain separate manual checks.
