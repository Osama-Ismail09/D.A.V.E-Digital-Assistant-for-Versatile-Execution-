# ADR-006 — Separate Core Infrastructure from the App Entry Point

**Status:** Accepted

## Context

The project initially considered placing `core` under `app`. DAVE's planned architecture includes infrastructure that will be reused by multiple services and adapters rather than belonging only to the FastAPI entry point.

## Decision

Keep `core/` as a top-level Python package. Keep `app/` focused on the API/application entry point. Place shared infrastructure such as settings and logging in `core/`.

## Consequences

- Clearer separation of concerns.
- Shared infrastructure can be imported by future workers/services.
- Package/import conventions must remain consistent and lowercase.
