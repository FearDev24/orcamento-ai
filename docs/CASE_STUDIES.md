# Case studies

## 1. Financial validation centralization

- **Problem identified:** REST and AI tool inputs reached persistence without a single visible validation boundary.
- **Expected behavior:** invalid or ambiguous financial data must be rejected before persistence.
- **Observed behavior:** `TransacaoService.salvar` delegated directly to the repository.
- **Requirements defined:** positive amount, maximum two decimal places, required fields, trimmed bounded description, default current date, no future dates.
- **Agent instructions:** preserve Java/Spring, do not rewrite the application, add tests independent of external AI services.
- **Alternatives:** controller-only validation; JPA annotations only; service validation plus persistence constraints.
- **Chosen implementation:** service validation plus `@Column` precision/nullability.
- **Files modified:** `TransacaoService.java`, `Transacao.java`, `RegraNegocioException.java`, `TransacaoServiceTest.java`.
- **Tests executed:** Maven test attempted on 2026-12-07.
- **Result:** official build blocked before compilation because the environment has JDK 17 and the project targets Java 21; a compatibility run with `--release 17` passed 6 tests.
- **Limitations:** the official test result still requires rerun with JDK 21.
- **Human participation:** requirements and acceptance were supplied by the owner; final review remains pending.
- **Commit reference:** `e44d13e` and `02070b2` on `portfolio/professional-audit`.

## 2. Safe operational errors

- **Problem identified:** the global exception handler returned `e.getMessage()` to clients.
- **Expected behavior:** clients receive an actionable safe message without stack or infrastructure details.
- **Observed behavior:** internal exception messages could be exposed.
- **Chosen implementation:** stable error codes and generic response for unexpected failures.
- **Files modified:** `GlobalExceptionHandler.java`.
- **Validation:** static review completed; HTTP smoke test requires JDK 21.
- **Human participation:** final review pending.

## 3. Failure cleanup in the audio adapter

- **Problem identified:** a failure during conversion, transcription, LLM execution or TTS could leave temporary files behind.
- **Expected behavior:** the adapter must clean temporary artifacts on success and failure.
- **Chosen implementation:** `AudioController` now uses `try/finally` and rejects an empty upload before starting the pipeline.
- **Files modified:** `AudioController.java`.
- **Validation:** source compilation and the 6-test compatibility suite passed with `--release 17`; audio binaries were not available for an end-to-end test.
- **Human participation:** final review pending.
