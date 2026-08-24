# D.A.V.E. — Digital Assistant for Versatile Execution

> A modular, hybrid AI assistant designed for local-first operation, cloud-assisted reasoning, tool execution, voice, vision, memory, and secure multi-device access.

## Project Status

**Current milestone:** Phase 1 — Foundation & Infrastructure — **Complete**  
**Next milestone:** Phase 2 — AI Brain & Hybrid Router

D.A.V.E. is being developed incrementally as a long-running personal AI platform rather than a single chatbot script. The current implementation provides the server, configuration, logging, containerization, and development infrastructure that later AI, voice, vision, memory, and automation components will use.

## Vision

The long-term goal is an assistant that can:

- Run continuously on an always-on home computer/server.
- Accept requests from PCs, laptops, phones, microphones, and eventually cameras.
- Use cloud AI when online and appropriate.
- Fall back to a local model when offline.
- Prefer local execution for simple device/computer actions.
- Maintain local memory and searchable offline knowledge.
- Execute controlled tools such as opening files/apps, working with documents, and assisting with email workflows.
- Support wake-word voice interaction and spoken responses.
- Provide secure remote access from outside the home network.
- Use vision for physical workspace and design-assistance workflows.

## Implemented Architecture — Phase 1

```text
Windows Host
    |
    +-- Git / GitHub -------- source control and remote backup
    |
    +-- Docker Desktop
          |
          +-- WSL 2 Linux backend
                |
                +-- Docker Compose
                      |
                      +-- DAVE container
                            |
                            +-- Python 3.13
                            +-- FastAPI / Uvicorn
                            +-- Configuration (core/settings.py)
                            +-- Logging (core/logging.py)
                            +-- / endpoint
                            +-- /health endpoint

Host .env --------------------> runtime configuration (private)
Host logs/dave.log <----------> persistent container logs
```

See [`docs/architecture/phase-01-system-architecture.drawio`](docs/architecture/phase-01-system-architecture.drawio) for the editable Draw.io diagram.

## Target Hybrid AI Architecture

```text
Phone / PC / Laptop / Voice / Vision
                |
                v
          DAVE API Gateway
                |
                v
        Intent + Task Router
         /       |        \
        /        |         \
 Local Tools  AI Router   Memory/RAG
               /   \
              /     \
      Cloud Model   Local Model
          |             |
          +------v------+
                 |
             Response
                 |
       Text / Voice / Actions
```

This is a **target architecture**, not a claim that these components are already implemented.

## Technology Stack

### Implemented

- Python 3.13
- FastAPI
- Uvicorn
- Pydantic Settings
- Python logging
- Git + GitHub
- Docker Desktop
- WSL 2
- Docker Compose

### Planned

- Cloud LLM provider(s)
- Local LLM inference
- Local database and retrieval/memory layer
- Speech-to-text / wake word / text-to-speech
- Controlled computer automation tools
- Secure remote client access
- Vision/camera pipeline

## Repository Structure

```text
DAVE/
├── app/                  # FastAPI application entry point
├── clients/              # External service/device clients
├── config/               # Non-secret configuration resources
├── core/                 # Core application infrastructure
│   ├── __init__.py
│   ├── settings.py
│   └── logging.py
├── data/                  # Local application data
├── docker/
│   └── Dockerfile
├── docs/                  # Engineering documentation
├── logs/                  # Runtime logs (log files ignored by Git)
├── scripts/               # Project utility/maintenance scripts
├── tests/                 # Automated tests
├── .dockerignore
├── .env                   # Private local configuration; ignored by Git
├── .env.example           # Safe configuration template
├── .gitignore
├── compose.yml            # or compose.yaml, depending on repository filename
└── requirements.txt
```

## Running the Current Server

### Local development

```powershell
python -m uvicorn app.main:app --reload
```

### Docker

```powershell
docker compose build
docker compose up -d
```

Check the service:

```text
http://127.0.0.1:8000/
http://127.0.0.1:8000/health
```

View logs:

```powershell
docker compose logs -f
```

Stop the stack:

```powershell
docker compose down
```

## Security Principles

- Secrets are stored in `.env`, which is excluded from Git and the Docker build context.
- `.env.example` documents required variables without containing credentials.
- Runtime log files are kept out of source control.
- Local models, uploads, memory data, and local databases are intended to remain outside Git.
- Future computer-control functionality will use explicit tools and permission boundaries rather than unrestricted model shell access.
- Future remote access will require authentication and encrypted transport before exposure outside the local machine/network.

## Documentation

- [Development Roadmap](docs/roadmap.md)
- [Phase 1 Engineering Report](docs/phases/phase-01-foundation.md)
- [Architecture Decision Records](docs/decisions/)
- [Phase 1 Draw.io Architecture](docs/architecture/phase-01-system-architecture.drawio)
- [Target Hybrid AI Draw.io Architecture](docs/architecture/target-hybrid-ai-architecture.drawio)

## Current Health

Phase 1 has been manually verified by:

- Starting FastAPI locally.
- Confirming `/` and `/health` responses.
- Confirming application and request logs in the terminal.
- Confirming persistent logs in `logs/dave.log`.
- Building the Docker image successfully.
- Running DAVE through Docker Compose.
- Confirming Docker's recurring health check receives HTTP `200 OK`.
- Confirming host/container log persistence.

## Next

Phase 2 begins with a provider-neutral AI interface, followed by cloud/local providers, connectivity-aware routing, task routing, and automatic fallback.

---

**D.A.V.E.** stands for **Digital Assistant for Versatile Execution**.
