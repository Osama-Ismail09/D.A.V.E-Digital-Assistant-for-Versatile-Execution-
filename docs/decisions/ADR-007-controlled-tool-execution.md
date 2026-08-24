# ADR-007 — Controlled Tool Execution

**Status:** Planned architectural principle

## Context

DAVE is intended to open applications/files, edit content, assist with email, and eventually operate authorized computers remotely. Giving a language model unrestricted shell or desktop control would create unnecessary security and reliability risk.

## Decision

Expose computer capabilities through explicit, typed tools with scoped permissions, validation, audit logging, and confirmation requirements for consequential operations. The AI selects/request tools; a deterministic execution layer enforces policy.

## Consequences

- More engineering work than direct arbitrary command execution.
- Better safety, auditability, testing, and per-device permission control.
- Enables local execution for simple actions without requiring a cloud model.
