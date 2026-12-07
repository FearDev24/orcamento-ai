# Architecture

## Current boundaries

The application has four practical layers:

1. Controllers receive HTTP requests and delegate.
2. `TransacaoService` validates and normalizes financial operations.
3. `TransacaoRepository` persists entities with Spring Data JPA.
4. `OrcamentoTools` exposes selected service operations to Spring AI.

Audio services are adapters around local processes. They are optional demonstration infrastructure and must not contain financial rules.

## Important invariant

Every transaction enters through `TransacaoService.salvar`, whether the caller is REST, a tool, a test or a future import pipeline. This keeps amount precision and date validation in one place.

## Persistence boundary

H2 file persistence is the current demonstration choice. The entity stores monetary values with precision 19 and scale 2. A future PostgreSQL migration must preserve this invariant and add migrations before any production use.
