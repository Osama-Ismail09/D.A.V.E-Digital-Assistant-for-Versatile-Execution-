# ADR-003 — Docker and Docker Compose for Deployment

**Status:** Accepted

## Context

DAVE is being developed on Windows but is intended to run on multiple machines and eventually on an always-on host. Manual environment recreation would make deployments fragile.

## Decision

Containerize the DAVE server using Docker with a Linux/Python image. Use Docker Compose to define runtime configuration, ports, volumes, restart behavior, and health checks. On Windows development machines, use Docker Desktop with the WSL 2 backend.

## Consequences

- Reproducible application runtime across compatible hosts.
- Dependencies are declared rather than assumed.
- Host/container filesystem and networking boundaries must be designed explicitly.
- Hardware integrations such as microphones, cameras, and GPUs may require host-specific adapters or device passthrough rather than placing every hardware function in the main container.
