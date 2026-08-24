# ADR-002 — FastAPI as DAVE's Central API Layer

**Status:** Accepted

## Context

DAVE is intended to support multiple clients and services: desktop/laptop clients, a phone, voice services, cameras, AI providers, and tool workers. These components need a defined communication boundary.

## Decision

Use FastAPI as the initial central HTTP API layer, served by Uvicorn.

## Consequences

- Python-native integration with planned AI/ML components.
- Typed request/response models can be introduced as the API grows.
- `/health` provides a standard monitoring point.
- Remote exposure will require authentication, authorization, TLS/encrypted transport, and network hardening before being considered safe.
