# ADR-013 — Docker-to-Host Ollama Networking

**Status:** Accepted and implemented in Phase 2

## Context

When DAVE runs inside Docker, `127.0.0.1` refers to the container rather than the Windows host where Ollama is running.

## Decision

Keep normal Windows development configured for `127.0.0.1:11434`, but override `OLLAMA_BASE_URL` inside Docker Compose to use `host.docker.internal:11434`.

The current development Compose configuration also sets `TZ=Asia/Dubai` so container log timestamps match the host development timezone.

## Consequences

- Dockerized DAVE can use the same host Ollama runtime as direct Windows development.
- The networking choice is Docker Desktop-specific and may need a different host gateway strategy on other deployment platforms.
- Timezone should become deployment-configurable rather than assumed globally.
