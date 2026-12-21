# Development Roadmap

## Phase 0 — Product and architecture specification
**Status:** Complete
Product requirements, architecture, decision record, protocol direction, security model, development and test strategy, and acceptance criteria are documented.

## Phase 1 — Protocol and contract
**Status:** Initial implementation complete; hardening remains
Implemented: protocol 1.0 schema, strict parser, action argument validation, dependency validation, action catalogue, examples, and tests.
Remaining: formal result schema, richer compatibility tests, and protocol migration policy.

## Phase 2 — Core execution engine
**Status:** Initial implementation complete; hardening remains
Implemented: CLI, workspace path manager, filesystem executor, argv-only terminal executor, selected Git operations, policy engine, sequential scheduler, SQLite task/action journal, bounded outputs, and secret redaction.
Remaining: cancellation, crash recovery, atomic file updates, durable approval state, and hardened race-free filesystem access.

## Phase 3 — AI handoff
**Status:** Initial implementation complete
Implemented: JSON file import, paste import, result copy, copy-ready prompts, and optional OpenAI-compatible provider adapter.
Remaining: provider-specific adapters and durable conversation history.

## Phase 4 — Iterative feedback
**Status:** Basic manual continuation implemented
The dashboard sends the latest execution result to a configured planner or creates a copy-ready prompt for an external AI. The planner must inspect results and submit the next plan. There is no unbounded autonomous loop.

## Phase 5 — Dashboard and integrations
**Status:** Initial local dashboard implemented
Implemented: task chat/handoff, JSON plan editor, file import, background execution, polled per-action progress, execution results, exact approval prompts, workspace display, task history, and result/prompt copy controls. The dashboard binds to loopback.
Remaining: live stdout/stderr streaming, richer task detail, and additional supported provider integrations.

## Phase 6 — Production readiness
**Status:** Not complete
Required before release: local macOS installation and end-to-end testing, security review, crash/recovery tests, packaging review, user documentation, and release process.

## Delivery rule
A phase is not complete because its files exist. It is complete only when its acceptance criteria pass. Record scope and architecture changes in docs/DECISIONS.md.
