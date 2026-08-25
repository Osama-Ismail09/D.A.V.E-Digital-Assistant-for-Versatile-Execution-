# ADR-008 — Common AI Provider Abstraction

**Status:** Accepted and implemented in Phase 2

## Context

DAVE is expected to support multiple cloud and local AI backends. Directly coupling the API layer to a vendor would make later providers expensive to add and difficult to test.

## Decision

Define a common `AIProvider` interface and implement each backend as an adapter. `AIService` and routing logic operate against the common abstraction rather than vendor-specific APIs.

## Consequences

- New providers can be added without rewriting the chat endpoint.
- Provider-specific differences are isolated behind adapters.
- A richer capability descriptor will eventually be required for modalities, context limits, tools, streaming, and other non-uniform features.
