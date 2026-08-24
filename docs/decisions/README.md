# Architecture Decision Records (ADRs)

Architecture Decision Records document important technical choices, the context that motivated them, and their consequences.

| ADR | Decision | Status |
|---|---|---|
| [ADR-001](ADR-001-hybrid-ai-architecture.md) | Hybrid cloud/local AI architecture | Accepted / implementation begins Phase 2 |
| [ADR-002](ADR-002-fastapi-api-layer.md) | FastAPI as the central API layer | Accepted |
| [ADR-003](ADR-003-docker-containerization.md) | Docker + Compose for reproducible deployment | Accepted |
| [ADR-004](ADR-004-configuration-and-secrets.md) | Environment-based configuration and secret isolation | Accepted |
| [ADR-005](ADR-005-application-logging.md) | Dedicated DAVE logger with persistent file output | Accepted |
| [ADR-006](ADR-006-modular-top-level-core.md) | Keep core infrastructure separate from the app entry point | Accepted |
| [ADR-007](ADR-007-controlled-tool-execution.md) | Controlled tool interfaces instead of unrestricted model execution | Planned principle |
