# ADR-004 — Environment-Based Configuration and Secret Isolation

**Status:** Accepted

## Context

DAVE will eventually require API credentials, service URLs, authentication settings, model configuration, and machine-specific values. Hard-coding these values would make source control unsafe and deployments inflexible.

## Decision

Use `pydantic-settings` as the application settings layer. Read machine/runtime values from `.env`. Keep `.env` out of Git and Docker build contexts. Commit `.env.example` as a safe template.

## Consequences

- Source code remains environment-independent.
- Credentials can be rotated without changing code.
- Developers/operators must provision secrets separately on each host.
- A stronger secrets manager may replace plain `.env` for later production/remote deployments.
