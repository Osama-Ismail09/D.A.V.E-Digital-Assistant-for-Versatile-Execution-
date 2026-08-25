# ADR-010 — Routing Modes and AUTO v1 Policy

**Status:** Accepted and implemented in Phase 2

## Context

Users and future subsystems need explicit control over whether DAVE uses local or cloud inference, while also supporting an automatic mode.

## Decision

Expose four routing modes:

- `AUTO` — DAVE chooses; v1 prefers local and uses cloud when local is unavailable.
- `LOCAL` — use local AI inference.
- `CLOUD` — prefer cloud inference; the current implementation may fall back to local for continuity.
- `OFFLINE` — require local AI inference.

## Consequences

- Routing intent is explicit and testable.
- AUTO v1 minimizes cloud cost and is deterministic.
- AUTO is not yet task/capability aware.
- `OFFLINE` is not yet a complete network sandbox for future tools; that policy must be enforced beyond the AI layer later.
