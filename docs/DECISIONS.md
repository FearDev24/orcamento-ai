# Architecture decisions

## DEC-001 — Keep Java/Spring as the primary application

The project already has a working Java/Spring shape and the portfolio goal is to demonstrate review and evolution of an existing system. A full rewrite to Python/FastAPI would remove evidence of the original project and is not justified by the current requirements.

## DEC-002 — Validate at the service boundary

Financial values, required fields and dates are validated in `TransacaoService`, not only in controllers or prompts. AI output is untrusted input.

## DEC-003 — Disable H2 console by default

The console is useful for local demonstrations but should not be exposed by default. `ORCAMENTO_H2_CONSOLE=true` is an explicit local opt-in.

## DEC-004 — Do not claim external integrations as tested

Ollama, FFmpeg, Whisper.cpp and Piper remain optional adapters. They are documented as experimental until a compatible environment exercises them.
