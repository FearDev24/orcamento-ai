# Extensão complementar Python/FastAPI

> **Status:** implementada como módulo local em [`integrations/python-fastapi`](../integrations/python-fastapi/README.md). A integração com o domínio Java permanece deliberadamente separada.

## Intenção

Construir uma extensão pequena para aproximar o projeto de cenários de automação financeira e da stack Python/FastAPI, sem substituir o núcleo Java/Spring Boot já existente.

## Fronteira

O módulo Python é um serviço auxiliar de ingestão e normalização. O Java continua sendo a fonte das regras de transação, saldo e persistência principal.

```text
CSV bancário / documento fictício
          |
          v
FastAPI: validar -> normalizar -> categorizar -> produzir relatório
          |
          v
Contrato REST versionado / evento de importação
          |
          v
Spring Boot: regras financeiras e persistência do produto
```

## Endpoints implementados

- `POST /v1/imports/preview`: valida o arquivo sem persistir;
- `POST /v1/imports`: cria uma importação idempotente por SHA-256;
- `GET /v1/imports/{id}`: retorna estado e contagens;
- `GET /v1/imports/{id}/reconciliation`: retorna divergências e sugestões;
- `PATCH /v1/imports/{id}/transactions/{transaction_id}`: registra revisão humana;
- `GET /health`: health check.

## Critérios de aceite cobertos

1. O mesmo arquivo não cria duas importações.
2. Datas e valores inválidos aparecem como erros de linha.
3. Valores usam `Decimal` e escala de duas casas.
4. Possíveis duplicatas recebem fingerprint e permanecem visíveis para revisão.
5. A categorização determinística é explicável e pode ser aprovada por uma pessoa.
6. Os testes usam apenas dados fictícios e SQLite em memória.
7. PostgreSQL é opcional via Docker Compose, sem alterar o núcleo Java.

## Implementação e validação

- Código: `integrations/python-fastapi/app/`.
- Testes: `integrations/python-fastapi/tests/test_api.py`.
- Dependências: `pyproject.toml`.
- OpenAPI: gerado automaticamente pelo FastAPI em `/docs`.
- Integração de produção com Java: ainda não declarada como concluída; o contrato versionado é a fronteira atual.

O módulo é funcional localmente, mas ainda não possui autenticação, migrações versionadas, observabilidade de produção ou ingestão de documentos reais.
