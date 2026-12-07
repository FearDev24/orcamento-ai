# Roadmap

## Next increments

1. Add request tracing and audit history around the existing idempotency-key protection.
2. Add date/category filters and a summary endpoint with explicit period semantics.
3. Add CSV import as an isolated application service with preview and human confirmation.
4. Add document extraction as an experimental adapter; never persist an AI result without validation status.
5. Add PostgreSQL profile and containerized local demo after the domain tests are stable.
6. Add authentication and per-user data isolation before presenting the project as multi-user.

## Out of scope for the current slice

- Rewriting the project in another language.
- Claiming accounting compliance.
- Treating LLM output as an authoritative financial record.
