# Phase 0 Specification

## 1. Objective
Phase 0 established the product definition, system boundaries, user decisions, security principles, protocol direction, repository conventions, and measurable acceptance criteria.

**Status: Complete.** The project has moved into implementation. This document records the original specification and is retained for decision history.

## 2. Approved baseline
- Product: local-first, model-independent coding agent runtime.
- Platform: macOS first.
- Runtime language: Python.
- Interface: CLI and local dashboard.
- Operations: filesystem, terminal, and Git.
- Handoff: JSON file import, paste import, and optional supported provider integrations.
- Instruction content: JSON actions plus Markdown explanation.
- Permissions: automatic safe actions, exact approval for risky actions, deny prohibited actions.
- Persistence: SQLite.
- Testing: pytest.
- No local AI model requirement.
- No mandatory AI API requirement for core execution.

## 3. Original Phase 0 deliverables
Product requirements, architecture, decisions, protocol, security, roadmap, development, testing, execution engine, model integration, and contributor instructions are documented in this repository.

## 4. Implementation status
Runtime code, protocol schema, CLI, dashboard, executors, policy checks, SQLite journal, provider adapter, examples, tests, and CI have since been added. See [Implementation status](IMPLEMENTATION_STATUS.md) and [Roadmap](ROADMAP.md).

## 5. Phase 0 exit criteria
The original specification and architecture decisions are recorded. Implementation has begun. Open hardening items remain tracked in the roadmap.

## 6. Historical note
The original Phase 0 scope excluded runtime code and dashboard implementation. That restriction applied only while writing the specification. It is superseded by the accepted implementation roadmap and revised dashboard decision.
