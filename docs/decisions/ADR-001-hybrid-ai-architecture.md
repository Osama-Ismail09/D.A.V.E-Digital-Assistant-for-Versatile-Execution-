# ADR-001 — Hybrid Cloud/Local AI Architecture

**Status:** Accepted; implementation begins in Phase 2

## Context

DAVE must remain useful without internet access while still benefiting from stronger cloud models when connectivity is available. Some tasks, such as opening a local file or launching an application, should not require a cloud model. More complex writing/reasoning tasks may benefit from one.

## Decision

Use a provider-neutral AI layer with a routing component that can select between cloud and local inference. Routing will consider connectivity, task type, explicit user preference, provider health, and future privacy/cost policies.

Cloud failure should be able to fall back to local inference when the request can reasonably be handled locally.

## Consequences

- DAVE is not coupled to one model vendor.
- Offline operation remains possible.
- Routing logic becomes a first-class subsystem that requires testing.
- Local hardware capability will limit offline model quality/performance.
- Cloud usage may incur separate API costs.
- Stored cloud answers may improve offline retrieval through memory/RAG, but this is distinct from continuously retraining local model weights.
