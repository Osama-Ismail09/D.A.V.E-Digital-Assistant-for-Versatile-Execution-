# DAVE Engineering Documentation

This directory contains DAVE's engineering history, architecture, decision records, phase reports, and roadmap.

## Start Here

- [Development Roadmap](roadmap.md)
- [Phase 2 Engineering Report](phases/phase-02-hybrid-ai/engineering-report.md)
- [Phase 2 Test Validation](phases/phase-02-hybrid-ai/test-validation.md)
- [Phase 2 Hybrid AI Architecture](architecture/phase-02-hybrid-ai-architecture.md)
- [Architecture Decision Records](decisions/README.md)

## Structure

```text
docs/
├── README.md
├── roadmap.md
├── architecture/
│   ├── phase-01-system-architecture.drawio
│   ├── phase-02-hybrid-ai-architecture.md
│   └── target-hybrid-ai-architecture.drawio
├── decisions/
│   ├── README.md
│   └── ADR-001 ... ADR-013
└── phases/
    ├── phase-01-foundation/
    │   └── engineering-report.md
    └── phase-02-hybrid-ai/
        ├── engineering-report.md
        └── test-validation.md
```

## Documentation Conventions

- **Markdown (`.md`)** is the default for repository documentation because it renders directly on GitHub and produces readable diffs in Git.
- **Draw.io (`.drawio`)** is retained for editable architecture diagrams.
- Phase reports preserve what was built and learned at a point in time.
- ADRs preserve important architectural decisions.
- `roadmap.md` is a living document and should reflect the current plan.
- The project-root `README.md` should describe the current version of DAVE; historical README versions are preserved by Git history rather than duplicated here.
