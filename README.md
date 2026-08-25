# DAVE — Digital Assistant for Versatile Execution

DAVE is a modular hybrid digital-assistant project designed to combine **local AI**, **cloud AI**, offline resilience, and future memory, knowledge, tool, and voice capabilities behind a provider-agnostic architecture.

The project is being developed incrementally, with each phase documented through engineering reports, architecture records, validation results, and Architecture Decision Records (ADRs).

## Project Status

| Phase | Focus | Status |
|---|---|---|
| Phase 1 | Foundation & Containerization | Complete |
| Phase 2 | Hybrid AI Foundation | Complete |
| Phase 3 | Memory & Offline Knowledge | Next |

DAVE currently has a tested hybrid inference foundation capable of routing requests between OpenAI and a local Ollama model.

## Current Capabilities

Phase 2 added:

- Common `AIProvider` abstraction
- OpenAI cloud provider
- Ollama local provider
- Qwen3 4B local model
- Connectivity detection
- AI router
- Routing modes: `auto`, `local`, `cloud`, and `offline`
- Hybrid `/api/chat` endpoint
- Automatic provider fallback
- Structured diagnostic errors with diagnostic IDs
- Persistent application logging
- Dockerized cloud + local routing
- Docker-to-host Ollama connectivity

## Hybrid AI Architecture

```text
Client / Swagger / future UI
            |
            v
      FastAPI /api/chat
            |
            v
         AIRouter
        /       \
       v         v
OllamaProvider  OpenAIProvider
       |             |
       v             v
   Qwen3 4B        OpenAI
     LOCAL          CLOUD
```

DAVE's API and service layers operate against a common provider abstraction rather than directly depending on a specific AI vendor. This leaves room for additional providers without redesigning the central chat API.

More detail is available in the [Phase 2 Hybrid AI Architecture](docs/architecture/phase-02-hybrid-ai-architecture.md).

## Routing Modes

| Mode | AI inference behavior | Internet behavior |
|---|---|---|
| `auto` | DAVE chooses; AUTO v1 prefers local | Allowed |
| `local` | Local provider | Other future DAVE tools may still use the internet |
| `cloud` | Cloud preferred; local fallback currently allowed | Allowed |
| `offline` | Local provider only | Intended to become a system-wide no-internet guarantee |

> `offline` currently controls AI-provider routing. Full network and tool-level offline enforcement is future work.

AUTO is intentionally simple in the current version. Future routing can consider task complexity, privacy, cost, latency, provider health, context size, capabilities, tool requirements, and local hardware load.

## Project Structure

```text
DAVE/
├── app/                 # FastAPI application and API routes
├── core/                # Routing, connectivity, settings, errors, and core services
├── providers/           # Cloud and local AI provider adapters
├── docker/              # Docker image configuration
├── docs/                # Engineering documentation and ADRs
├── logs/                # Persistent application logs
├── compose.yml          # Docker Compose configuration
├── requirements.txt     # Python dependencies
└── README.md            # Project overview
```

The documentation directory is organized separately from runtime code so architectural history and implementation remain easy to navigate.

## Local Development

Activate the Python virtual environment and make sure Ollama is running.

Start DAVE:

```powershell
python -m uvicorn app.main:app --reload
```

Swagger / OpenAPI interface:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

## Docker Development

Make sure Docker Desktop and Ollama are running, then build and start DAVE:

```powershell
docker compose build
docker compose up
```

When containerized, DAVE uses `host.docker.internal:11434` to reach Ollama running on the Windows host.

Stop the stack cleanly with:

```powershell
docker compose down
```

## Configuration and Secrets

Runtime configuration is loaded from environment variables.

Secrets belong in `.env` and **must not be committed to Git**. A safe example environment file should contain variable names and placeholder values only.

Important AI configuration includes:

```text
OPENAI_API_KEY
OPENAI_MODEL
OLLAMA_BASE_URL
OLLAMA_MODEL
```

## Logging and Diagnostics

DAVE writes application logs to:

```text
logs/dave.log
```

Known DAVE errors can carry:

- a human-readable message,
- a stable error code, and
- a unique diagnostic ID.

This allows the API to return a concise diagnostic reference while technical details remain available in persistent logs.

Phase 2 validated this behavior when both the local and cloud AI paths were deliberately made unavailable.

## Current Limitations

The current system is an engineering foundation rather than a finished personal assistant.

Not yet implemented:

- capability-aware AUTO routing,
- system-wide offline enforcement,
- durable conversational memory,
- offline knowledge retrieval,
- controlled tool/action execution,
- voice and wake-word interaction,
- production security hardening, and
- automated coverage for all currently manual integration tests.

These are intentionally deferred to later development phases.

## Next Phase — Memory & Offline Knowledge

Phase 3 will extend the hybrid AI foundation with persistent memory and local knowledge capabilities.

The planned direction includes:

- memory architecture and boundaries,
- local persistence,
- conversation/session storage,
- relevant-context retrieval,
- local document and knowledge ingestion,
- privacy, retention, and deletion rules,
- offline behavior, and
- memory/knowledge diagnostics and testing.

See the [Development Roadmap](docs/roadmap.md) for the current plan.

## Engineering Documentation

The repository includes engineering documentation intended to preserve both the current design and the history of how DAVE evolved.

Start with the [Documentation Index](docs/README.md).

Key documents:

- [Development Roadmap](docs/roadmap.md)
- [Phase 1 Engineering Report](docs/phases/phase-01-foundation/engineering-report.md)
- [Phase 2 Engineering Report](docs/phases/phase-02-hybrid-ai/engineering-report.md)
- [Phase 2 Test & Validation Record](docs/phases/phase-02-hybrid-ai/test-validation.md)
- [Phase 2 Hybrid AI Architecture](docs/architecture/phase-02-hybrid-ai-architecture.md)
- [Architecture Decision Records](docs/decisions/README.md)

The root README describes the **current** state of DAVE. Historical changes are preserved through Git history and phase-specific engineering documentation rather than duplicate root README files.

## Development Principles

DAVE is being built around a few core engineering principles:

- **Modularity** — provider and platform-specific behavior stays behind explicit interfaces.
- **Local-first capability** — useful operation should remain possible without depending entirely on cloud AI.
- **Controlled execution** — future tools should operate through defined interfaces rather than unrestricted model execution.
- **Observability** — routing, failures, and system behavior should be diagnosable.
- **Incremental architecture** — capabilities are added in documented phases rather than tightly coupling the entire system at once.

---

**DAVE — Digital Assistant for Versatile Execution**
