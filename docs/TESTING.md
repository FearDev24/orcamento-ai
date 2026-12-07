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

On 2026-12-07 the repository was inspected with JDK 17, while `pom.xml` targets Java 21. The official command stopped with `release version 21 not supported`. A compatibility run with `--release 17` then passed 6 tests: 1 context test and 5 transaction-rule tests. This is useful source validation but is not a replacement for the required Java 21 run.
