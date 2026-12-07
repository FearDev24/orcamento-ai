# Orçamento AI

[Português (Brasil)](README.pt-BR.md)

Orçamento AI is a work-in-progress personal finance assistant built with Java, Spring Boot, Spring AI, JPA and H2. It is the portfolio project used to demonstrate domain rules, REST APIs, local LLM tool calling and AI-assisted software engineering.

> **Portfolio focus:** Java 21, Spring Boot, Spring AI, Ollama, REST APIs, monetary precision,
> idempotent writes, and a complementary Python/FastAPI CSV importer with duplicate detection and
> human review. The Java suite passed **8 tests** and the local Python suite passed **4 tests**.
> The Python module works locally; productive integration with the Java financial core remains pending.

## Project status

**MVP in development.** The domain model and manual transaction API are implemented. The assistant and audio pipeline are experimental integrations and require local services and binaries that are not committed to the repository.

This repository does not claim production readiness or completed accounting automation.

## Implemented capabilities

- Create and list income and expense transactions.
- Calculate the current balance using `BigDecimal`.
- Validate description, positive amount, transaction type, category and non-future date in the domain service.
- Expose REST endpoints for transactions and balance.
- Expose Spring AI tools for registering transactions, consulting balance and listing transactions.
- Persist data locally with H2.
- Experimental audio flow using FFmpeg, Whisper.cpp and Piper TTS.
- Browser demonstration interface in `src/main/resources/static/`.

## Architecture

```mermaid
flowchart LR
    Client[Browser or REST client] --> Controllers[REST controllers]
    Controllers --> Service[TransacaoService]
    Assistant[Spring AI assistant] --> Tools[OrcamentoTools]
    Tools --> Service
    Service --> Repository[Spring Data JPA]
    Repository --> H2[(H2)]
    Audio[AudioController] --> FFmpeg[FFmpeg]
    FFmpeg --> Whisper[Whisper.cpp]
    Whisper --> Assistant
    Assistant --> Piper[Piper TTS]
```

The service is the source of truth for financial validation. AI tool calling is an input channel, not a replacement for domain rules.

## Technology stack

- Java 21
- Spring Boot 4.x
- Spring AI with Ollama
- Spring Web MVC and Spring Data JPA
- H2 for local demonstration
- JUnit 5 and Spring Boot test slices
- Optional FFmpeg, Whisper.cpp and Piper binaries

## Getting started

Prerequisites:

- JDK 21 (the Maven build targets Java 21).
- Maven Wrapper, included as `mvnw`/`mvnw.cmd`.
- Ollama and the configured model only for assistant features.

Run the tests:

```powershell
.\mvnw.cmd test
```

Run the application:

```powershell
.\mvnw.cmd spring-boot:run
```

Open `http://localhost:8080` for the browser demo. The H2 console is disabled by default; enable it only for local inspection:

```powershell
$env:ORCAMENTO_H2_CONSOLE = "true"
.\mvnw.cmd spring-boot:run
```

Useful environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `ORCAMENTO_DB_PATH` | `./data/orcamento` | H2 file database path |
| `ORCAMENTO_DDL_AUTO` | `update` | Demo schema strategy; review before production |
| `ORCAMENTO_H2_CONSOLE` | `false` | Enables local H2 console |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama endpoint |
| `OLLAMA_CHAT_MODEL` | `qwen3:4b` | Chat model |
| `AUDIO_MAX_FILE_SIZE` | `15MB` | Maximum uploaded audio file |

## API examples

Create a transaction:

```http
POST /transacoes
Content-Type: application/json

{
  "descricao": "Mercado",
  "valor": 45.90,
  "tipo": "DESPESA",
  "categoria": "ALIMENTACAO",
  "data": "2026-12-07"
}
```

Read transactions and balance:

```text
GET /transacoes
GET /transacoes/saldo
```

The assistant endpoint is experimental and requires a reachable Ollama service:

```text
GET /assistente?mensagem=Qual%20%C3%A9%20o%20meu%20saldo%3F
```

## Testing

`TransacaoServiceTest` covers positive money normalization, balance precision, required fields, excessive decimal places, future dates and idempotency-key replay/conflict behavior. These tests do not need an external LLM. On 2026-12-07, the official Java 21 Maven run passed all 8 tests.

## Complementary Python/FastAPI module

The local module in `integrations/python-fastapi` is an optional CSV statement importer and reconciliation service. It validates and normalizes rows, detects duplicate candidates with transaction fingerprints, proposes categories and leaves records pending human review. Java remains responsible for the financial domain and posting rules. The module’s local suite passed 4 tests with fictitious data and in-memory SQLite. It is not a replacement for the Java core or a production integration.

Reproduce the local Python validation:

```powershell
cd integrations/python-fastapi
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pytest -q
```

## AI-assisted development

The owner reports using OpenAI Codex, Claude Code and ChatGPT for planning, implementation, investigation and review. The repository documents the workflow and separates owner-confirmed facts from evidence that still requires human review. See [docs/AI_DEVELOPMENT.md](docs/AI_DEVELOPMENT.md) and [docs/CASE_STUDIES.md](docs/CASE_STUDIES.md).

## Known limitations and roadmap

- No authentication or multi-user isolation.
- The complementary CSV importer is local and separate; it does not yet perform production integration, authentication or document ingestion.
- Financial writes require a caller-provided idempotency key; replaying the same key returns the original operation, while reusing it with a different payload is rejected.
- Audio dependencies are external local tools and are not exercised by the unit tests.
- H2 is suitable for demonstration, not a production financial datastore.

See [docs/ROADMAP.md](docs/ROADMAP.md) for the next increments.

## Author and license

Leonardo Alves Delfino — junior software developer in transition from electronics and industrial technical work to software development.

No license file was present during this audit. No license is assumed on the author's behalf.
