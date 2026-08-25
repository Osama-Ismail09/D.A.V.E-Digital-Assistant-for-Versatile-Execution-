# ADR-001 — Hybrid Cloud/Local AI Architecture

**Status:** Accepted and implemented in Phase 2

## Context

DAVE must remain useful without internet access while still benefiting from stronger cloud models when connectivity is available. Local tasks should not require cloud inference, while more demanding tasks may benefit from a cloud provider.

## Decision

Use a provider-neutral AI layer with a routing component that can select between cloud and local inference.

Phase 2 implemented this architecture with:

- `OpenAIProvider` as the first cloud provider.
- `OllamaProvider` as the first local provider.
- Qwen3 4B as the first local model.
- `AIRouter` as the provider-selection layer.
- `AUTO`, `LOCAL`, `CLOUD`, and `OFFLINE` routing modes.
- Automatic fallback when a preferred provider is unavailable.

Routing remains intentionally extensible so later versions can consider task complexity, privacy, cost, latency, provider health, context size, capabilities, and local hardware load.

## Consequences

- DAVE is not coupled to one model vendor.
- Local/offline AI operation is possible.
- Cloud API usage can be reduced by preferring local inference.
- Provider health and routing behavior become first-class concerns that require testing and observability.
- Local hardware limits the capability and speed of offline models.
- `OFFLINE` currently constrains AI-provider routing; system-wide network/tool enforcement remains future work.
