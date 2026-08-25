# ADR-011 — Provider Failover and Connectivity Detection

**Status:** Accepted and implemented in Phase 2

## Context

A hybrid assistant should continue operating when either the local runtime or cloud connectivity is unavailable.

## Decision

Use a separate `ConnectivityDetector` and provider availability checks. The router can select an alternate provider when the preferred path is unavailable.

Phase 2 validated:

- Local unavailable + cloud available → AUTO selects OpenAI.
- Internet unavailable + local available → DAVE continues with Ollama.
- Both unavailable → structured service-unavailable diagnostic.

## Consequences

- DAVE degrades more gracefully than a single-provider design.
- Internet reachability is treated separately from provider configuration/authorization.
- Future health checks should become richer than simple reachability as more providers are added.
