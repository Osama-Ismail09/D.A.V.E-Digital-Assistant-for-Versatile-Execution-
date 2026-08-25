# ADR-012 — Structured Diagnostic Errors

**Status:** Accepted and implemented in Phase 2

## Context

Raw exceptions are useful to developers but poor user-facing behavior. DAVE also needs a way to correlate an API failure with technical logs.

## Decision

Introduce a DAVE-specific error hierarchy with:

- human-readable messages,
- stable error codes, and
- unique diagnostic IDs.

Known provider-unavailable failures return structured HTTP diagnostics while detailed context is written to DAVE logs.

## Consequences

- Users receive concise failures instead of raw tracebacks.
- Developers can correlate a diagnostic ID with persistent logs.
- Error handling should eventually be centralized as the API and tool surface grows.
