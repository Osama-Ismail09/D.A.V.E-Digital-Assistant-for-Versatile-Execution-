# Phase 2 Hybrid AI Architecture

**Status:** Implemented  
**Scope:** AI-provider selection and inference path

## Runtime Flow

```text
Client / Swagger / future UI
            |
            v
      FastAPI /api/chat
            |
            v
         AIRouter
      /      |       \
     /       |        \
Routing   Connectivity  Diagnostics
Mode       Detector
     \       |        /
      \      |       /
       Provider selection
          /       \
         v         v
 OpenAIProvider  OllamaProvider
       |              |
   Internet      local/host API
       |              |
     OpenAI          Ollama
                       |
                    Qwen3 4B
```

## Component Responsibilities

| Component | Responsibility | Current Notes |
|---|---|---|
| FastAPI `/api/chat` | Accept prompt + routing mode; serialize provider + response | Per-request provider selection |
| `AIService` | Invoke a selected `AIProvider` | Provider-agnostic |
| `AIRouter` | Select local/cloud provider | AUTO v1 prefers local |
| `ConnectivityDetector` | Determine cloud/internet reachability | Separate from provider authorization |
| `OpenAIProvider` | Cloud inference adapter | Uses configured API key/model |
| `OllamaProvider` | Local inference adapter | Uses Ollama HTTP API |
| `RoutingMode` | AUTO / LOCAL / CLOUD / OFFLINE semantics | OFFLINE tool-level enforcement is future work |
| DAVE error hierarchy | Error code + diagnostic ID | Supports traceable API failures |
| Logging | Console + persistent file diagnostics | Docker bind-mounted to host logs |
| Docker Compose | Runtime wiring | `host.docker.internal` reaches Windows Ollama |

## Modularity

The router and service layers depend on the common provider abstraction rather than directly on vendor APIs. This keeps the system open to additional adapters such as Anthropic, Gemini, LM Studio, and llama.cpp.

The next architectural pressure point is **capability-aware routing**. Providers will not necessarily share the same modalities, context limits, tool support, streaming behavior, latency, or cost. Before the provider list expands substantially, DAVE should introduce a provider capability/health descriptor.

## Docker Networking

Direct Windows development reaches Ollama at:

```text
http://127.0.0.1:11434
```

Dockerized DAVE overrides that value with:

```text
http://host.docker.internal:11434
```

because loopback inside the Linux container refers to the container itself rather than the Windows host.

## Related Decisions

- [ADR-001 — Hybrid Cloud/Local AI Architecture](../decisions/ADR-001-hybrid-ai-architecture.md)
- [ADR-008 — Common AI Provider Abstraction](../decisions/ADR-008-ai-provider-abstraction.md)
- [ADR-009 — Ollama as the First Local Inference Runtime](../decisions/ADR-009-local-inference-with-ollama.md)
- [ADR-010 — Routing Modes and AUTO v1 Policy](../decisions/ADR-010-routing-modes-and-auto-v1.md)
- [ADR-011 — Provider Failover and Connectivity Detection](../decisions/ADR-011-provider-failover-and-connectivity.md)
- [ADR-012 — Structured Diagnostic Errors](../decisions/ADR-012-structured-diagnostics.md)
- [ADR-013 — Docker-to-Host Ollama Networking](../decisions/ADR-013-docker-host-ollama-networking.md)
