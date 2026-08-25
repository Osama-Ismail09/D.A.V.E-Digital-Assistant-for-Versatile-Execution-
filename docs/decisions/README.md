# Architecture Decision Records (ADRs)

Architecture Decision Records capture important technical choices, the context that motivated them, and their consequences.

| ADR | Decision | Status |
|---|---|---|
| [ADR-001](ADR-001-hybrid-ai-architecture.md) | Hybrid cloud/local AI architecture | Accepted / implemented |
| [ADR-002](ADR-002-fastapi-api-layer.md) | FastAPI as the central API layer | Accepted |
| [ADR-003](ADR-003-docker-containerization.md) | Docker + Compose for reproducible deployment | Accepted |
| [ADR-004](ADR-004-configuration-and-secrets.md) | Environment-based configuration and secret isolation | Accepted |
| [ADR-005](ADR-005-application-logging.md) | Dedicated DAVE logger with persistent file output | Accepted |
| [ADR-006](ADR-006-modular-top-level-core.md) | Keep core infrastructure separate from the app entry point | Accepted |
| [ADR-007](ADR-007-controlled-tool-execution.md) | Controlled tool interfaces instead of unrestricted model execution | Planned principle |
| [ADR-008](ADR-008-ai-provider-abstraction.md) | Common AI provider abstraction | Accepted / implemented |
| [ADR-009](ADR-009-local-inference-with-ollama.md) | Ollama as the first local inference runtime | Accepted / implemented |
| [ADR-010](ADR-010-routing-modes-and-auto-v1.md) | Routing modes and AUTO v1 policy | Accepted / implemented |
| [ADR-011](ADR-011-provider-failover-and-connectivity.md) | Provider failover and connectivity detection | Accepted / implemented |
| [ADR-012](ADR-012-structured-diagnostics.md) | Structured diagnostic errors | Accepted / implemented |
| [ADR-013](ADR-013-docker-host-ollama-networking.md) | Docker-to-host Ollama networking | Accepted / implemented |

## Convention

Create a new ADR when a decision is architecturally significant, difficult to reverse, or likely to matter to future contributors. Update an ADR's status when implementation changes, but preserve the original decision history rather than silently replacing it.
