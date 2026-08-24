# ADR-005 — Dedicated Application Logging

**Status:** Accepted

## Context

DAVE will become a multi-component, long-running service. Debugging only through ad-hoc `print` statements would make failures difficult to diagnose. Initial use of generic logging configuration also conflicted with framework/Uvicorn logging behavior.

## Decision

Configure a dedicated named `dave` logger with explicit handlers. Write human-readable logs to both standard output and `logs/dave.log`. Persist the log directory through Docker Compose.

## Consequences

- Live development visibility and persistent history are both available.
- Application messages are distinguishable from framework logs.
- Long-running deployment will eventually require rotation, retention, structured logging/metrics, and privacy review of logged content.
