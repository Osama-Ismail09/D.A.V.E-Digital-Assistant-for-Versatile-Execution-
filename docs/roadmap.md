# DAVE Development Roadmap

## Current Status

| Phase | Focus | Status |
|---|---|---|
| Phase 1 | Foundation & Infrastructure | Complete |
| Phase 2 | Hybrid AI Foundation | Complete |
| Phase 3 | Memory & Offline Knowledge | Next |

## Phase 1 — Foundation & Infrastructure

Completed foundation includes project structure, Git/GitHub workflow, Python environment, FastAPI, health endpoints, configuration/secrets, persistent logging, Docker/WSL 2, Compose, and container health monitoring.

See [Phase 1 Engineering Report](phases/phase-01-foundation/engineering-report.md).

## Phase 2 — Hybrid AI Foundation

Completed:

- Common AI provider abstraction.
- OpenAI cloud provider.
- Ollama local provider with Qwen3 4B.
- Connectivity detector.
- AI router.
- `AUTO`, `LOCAL`, `CLOUD`, and `OFFLINE` routing modes.
- Hybrid `/api/chat` endpoint.
- Cloud/local/offline/AUTO validation.
- Automatic failover.
- Structured diagnostics and diagnostic IDs.
- Dockerized hybrid routing.
- Persistent Docker logs and development timezone alignment.

See [Phase 2 Engineering Report](phases/phase-02-hybrid-ai/engineering-report.md) and [Phase 2 Test Validation](phases/phase-02-hybrid-ai/test-validation.md).

## Phase 3 — Memory & Offline Knowledge

Planned direction:

1. Define memory boundaries: session memory, durable memory, user-approved stored knowledge, and system metadata.
2. Choose the local persistence layer and data model.
3. Create storage/repository interfaces so persistence can be replaced later.
4. Implement conversation/session persistence.
5. Retrieve relevant prior context without blindly injecting full history.
6. Add local document/knowledge ingestion.
7. Introduce embeddings/vector retrieval only where it materially improves retrieval.
8. Define privacy, retention, deletion, and offline behavior.
9. Add memory/knowledge diagnostics and tests.
10. Integrate persistence with Docker and create the Phase 3 checkpoint.

## Later Direction

- Capability-aware AUTO routing based on task complexity, privacy, cost, latency, provider health, context size, tool requirements, and local hardware load.
- Tool/action system for local applications, files, web/cloud services, and permissions.
- True OFFLINE enforcement across all network-capable components.
- Voice pipeline: wake word, speech-to-text, orchestration, and text-to-speech.
- Developer observability: routing traces, tool decisions, latency, cost/token metrics, and diagnostic IDs.
- Additional providers through adapters.
- Security hardening, secrets management, automated tests, CI/CD, packaging, and deployment profiles.

## Roadmap Principle

Keep DAVE modular. Add capabilities through explicit interfaces and services rather than embedding vendor, model, or platform assumptions into the API layer.
