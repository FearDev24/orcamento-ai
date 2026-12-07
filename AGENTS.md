# Agent instructions

## Before changing code

- Read `README.md` and the files in `docs/` relevant to the task.
- Keep financial rules in `TransacaoService`.
- Treat model output, audio transcription and uploaded files as untrusted input.
- Do not claim external services or tests are working without an observed result.

## After changing code

- Add or update a focused automated test.
- Run `.\mvnw.cmd test` with Java 21 when available.
- Update the relevant architecture, testing or case-study document.
- Review `git diff` before committing.
