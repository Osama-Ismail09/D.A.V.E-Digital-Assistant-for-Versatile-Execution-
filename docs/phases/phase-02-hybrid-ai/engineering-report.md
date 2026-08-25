# Phase 2 Engineering Report — Hybrid AI Foundation

**Project:** D.A.V.E. — Digital Assistant for Versatile Execution  
**Phase:** 2 — Hybrid AI Foundation  
**Status:** Complete  
**Outcome:** A tested hybrid AI service that can route between OpenAI and a local Ollama/Qwen3 4B model, survive single-provider failures, emit structured diagnostics, and run the same routing stack inside Docker.

## 1. Purpose

Phase 1 established DAVE's application, configuration, logging, Git, and Docker foundation. Phase 2 added the first real AI layer while preserving the project's modular design.

The primary goals were provider independence, local operation without per-request cloud charges, cloud capability when needed, deterministic routing, graceful failover, and observable failure handling.

## 2. Completed Scope

| Step | Deliverable | Status |
|---|---|---|
| 2.1 | Define common AI interface | Complete |
| 2.2 | Create AI provider architecture | Complete |
| 2.3 | Create cloud AI provider | Complete |
| 2.4 | Connect first cloud API | Complete |
| 2.5 | Create local AI provider | Complete |
| 2.6 | Install local inference system | Complete |
| 2.7 | Install/test first local model | Complete |
| 2.8 | Create connectivity detector | Complete |
| 2.9 | Create AI router | Complete |
| 2.10 | Define routing rules | Complete |
| 2.11 | Update chat endpoint | Complete |
| 2.12 | Test cloud responses | Complete |
| 2.13 | Test local responses | Complete |
| 2.14 | Test automatic failover | Complete |
| 2.15 | Logging/error handling | Complete |
| 2.16 | Docker integration | Complete |
| 2.17 | Git checkpoint | Complete |

## 3. Provider Architecture

DAVE now uses a common `AIProvider` abstraction rather than coupling `/api/chat` directly to a vendor.

Implemented providers:

- **OpenAIProvider** — first cloud provider.
- **OllamaProvider** — first local provider.
- **Qwen3 4B** — first local model served through Ollama.

The provider folders also leave room for additional cloud and local adapters without changing the central API design.

## 4. Routing Modes

Phase 2 introduced four modes:

- **AUTO** — v1 prefers local inference and selects cloud when local is unavailable.
- **LOCAL** — use local AI inference; other future DAVE tools are not automatically prevented from using the internet.
- **CLOUD** — prefer cloud inference; the current implementation may fall back to local for continuity.
- **OFFLINE** — require local AI inference. Full system-wide network/tool blocking is future work.

The distinction between LOCAL and OFFLINE is deliberate: local inference is a provider choice, while true offline operation is a broader system policy.

## 5. Connectivity and Failover

A separate `ConnectivityDetector` was introduced so internet/cloud reachability is not embedded in a specific provider.

Validated degraded states:

1. **Local unavailable + cloud available** → AUTO selected OpenAI.
2. **Internet unavailable + local available** → DAVE continued through Ollama.
3. **Local unavailable + cloud unavailable** → DAVE returned a structured HTTP 503 diagnostic instead of an unexplained crash.

## 6. Diagnostics and Logging

A DAVE-specific error hierarchy now supports:

- a readable message,
- a stable error code, and
- a unique diagnostic ID.

The API can expose the diagnostic ID while persistent logs retain technical context, making failures traceable without exposing raw internal exceptions as the normal user experience.

DAVE continues to write to both standard output and `logs/dave.log`.

## 7. Docker Integration

The Phase 1 image was updated to include the new `providers/` package.

Dockerized DAVE successfully reached:

- OpenAI through normal internet connectivity.
- Ollama running on the Windows host through `host.docker.internal:11434`.

The Compose bind mount persists `/app/logs` to the project's Windows `logs/` directory. The current development container uses `TZ=Asia/Dubai` so timestamps align with the host development environment.

## 8. Issues Encountered and Resolved

### OpenAI quota

Initial API calls returned a quota/billing error. API credits were added and the cloud path was re-tested successfully.

### Ollama availability and process control

Ollama was initially unavailable to an existing terminal after installation until the environment was refreshed. During failover testing, closing/killing one visible process did not always stop the server because background processes could remain or restart. The process listening on port `11434` and the desktop process were explicitly stopped to create a reliable failure state.

### Docker Engine unavailable

A Docker build initially failed because the CLI could not connect to the Docker API. Docker Desktop/Engine was started and validated before rebuilding.

### Container-to-host networking

`127.0.0.1:11434` did not represent the Windows host from inside the container. Compose now overrides the Ollama base URL with `host.docker.internal:11434`.

### Container time and persistent logs

Container timestamps initially reflected UTC. The Compose environment was corrected to set the development timezone. The log bind mount was verified and the container recreated, after which host-side `logs/dave.log` updated correctly.

## 9. Phase 2 Exit State

DAVE now has a working, tested hybrid inference foundation. The architecture remains modular and is ready for additional providers and more sophisticated routing.

Phase 2 intentionally does **not** solve durable conversational memory, offline knowledge retrieval, tool execution, voice, or system-wide offline enforcement. Those remain later-stage concerns.

## 10. Next Phase

Phase 3 focuses on **Memory & Offline Knowledge**: durable storage, retrieval boundaries, local knowledge ingestion, privacy/retention rules, and integration with the existing hybrid AI layer.
