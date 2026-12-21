# Development Roadmap

## Phase 0 — Product and architecture specification
**Status:** In progress
Deliverables: product requirements, architecture, decision record, protocol direction, security model, development and test strategy, acceptance criteria.
Exit: user reviews and accepts the specification.

## Phase 1 — Protocol and contract
**Status:** Not started
Deliverables: versioned JSON Schema for task packages and results, strict parser and validator, Markdown/JSON handoff parser, initial action catalogue, protocol examples, compatibility tests.
Acceptance: valid packages parse; invalid packages fail clearly; ambiguous pasted packages require selection; unknown actions and dependency cycles are rejected.

## Phase 2 — Core execution engine
**Status:** Not started
Deliverables: CLI, workspace manager, filesystem executor, terminal executor, Git executor, policy engine, sequential scheduler, SQLite state, execution logs.
Acceptance: a validated task can create and edit files, run approved commands, inspect Git, and return results; risky actions pause; denied actions never execute; state survives normal restart.

## Phase 3 — AI handoff
**Status:** Not started
Deliverables: JSON file import, paste import, feedback export, prompt templates, optional provider adapter interface.
Acceptance: user can move packages between an external AI and Web-agent without requiring a model API.

## Phase 4 — Iterative feedback
**Status:** Not started
Deliverables: task continuation, result summaries, corrective package import, resume and inspect commands, failure and interruption handling.
Acceptance: multi-step tasks can proceed through repeated AI-generated packages with clear state and audit history.

## Phase 5 — Extended integrations
**Status:** Not started
Potential deliverables: supported provider integrations, improved Git workflows, additional development tools, optional dashboard after CLI validation. Browser and general desktop control remain outside the initial coding-agent release.

## Phase 6 — Production readiness
**Status:** Not started
Deliverables: packaging, robust recovery, reliability testing, security review, installation documentation, examples, and release process.

## Delivery rule
Do not begin a later phase until the previous phase meets its exit criteria. Record scope and architecture changes in docs/DECISIONS.md.
