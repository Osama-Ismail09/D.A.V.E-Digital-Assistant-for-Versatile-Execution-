# ADR-009 — Ollama as the First Local Inference Runtime

**Status:** Accepted and implemented in Phase 2

## Context

DAVE requires a local AI path that does not consume per-request cloud credits and can continue working when internet access is unavailable.

## Decision

Use Ollama as the first local inference runtime and Qwen3 4B as the initial local model.

## Consequences

- DAVE can perform local inference without recurring API usage fees.
- The initial model fits the current desktop hardware class better than substantially larger models.
- Local quality and speed remain hardware/model dependent.
- LM Studio and llama.cpp remain future adapter candidates rather than being coupled into the core architecture.
