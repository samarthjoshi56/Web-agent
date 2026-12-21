# Phase 0 Specification

## 1. Objective
Establish the product definition, system boundaries, accepted decisions, security principles, protocol direction, repository conventions, and measurable acceptance criteria. Phase 0 does not implement the runtime.

## 2. Approved baseline
- Product: local-first, model-independent coding agent runtime.
- Platform: macOS first.
- Runtime language: Python.
- Interface: CLI first; dashboard later.
- Operations: filesystem, terminal, and Git.
- Handoff: JSON file import and paste-based import.
- Optional provider integrations: supported interfaces only.
- Instruction content: JSON actions plus Markdown explanation.
- Permissions: automatic safe actions, approval for risky actions, deny prohibited actions.
- Persistence direction: SQLite.
- Testing direction: pytest.
- No local AI model requirement.
- No mandatory AI API requirement for core execution.

## 3. Deliverables
- README.md — project overview.
- AGENTS.md — contributor instructions.
- PRODUCT_REQUIREMENTS.md — goals, scope, requirements.
- ARCHITECTURE.md — components and boundaries.
- DECISIONS.md — accepted decisions and rationale.
- PROTOCOL.md — instruction and result contract.
- SECURITY.md — threat model and policy.
- ROADMAP.md — development phases.
- DEVELOPMENT.md — development workflow.
- TESTING.md — test strategy.
- EXECUTION_ENGINE.md — executor behavior.
- MODEL_INTEGRATION.md — optional provider strategy.
- PHASE_0_SPEC.md — exit criteria.

## 4. Scope exclusions
No runtime code, CLI implementation, executor implementation, JSON Schema files, database migrations, provider clients, browser automation, or dashboard code during Phase 0. Examples in documentation are illustrative until formalized in Phase 1.

## 5. Open decisions for Phase 1
1. Minimum Python and macOS versions.
2. Packaging and installation.
3. Exact JSON Schema and protocol version.
4. Exact action catalogue and argument types.
5. Shell policy and command allowlist.
6. SQLite schema and retention.
7. Retry, timeout, cancellation, and recovery semantics.
8. Output limits and secret-redaction implementation.
9. CLI command names and interaction.
10. Provider adapter interface and supported providers.

## 6. Exit criteria
Phase 0 is complete when:
- Goals and non-goals are documented.
- User architecture decisions are recorded.
- Components and boundaries are documented.
- Protocol direction is documented.
- Threat model and permission categories are documented.
- First-release workflow is measurable.
- Contributor instructions are available.
- Open implementation decisions are listed.
- No runtime code has been introduced prematurely.
- The user has reviewed and accepted the specifications.

## 7. Phase 1 entry criteria
Before implementation: user accepts Phase 0 documents, protocol version is selected, initial action catalogue is agreed, first CLI workflow is agreed, and filesystem/terminal policy is specific enough to test.

## 8. Documentation definition of done
A document is complete when it is consistent with the accepted baseline, distinguishes decisions from proposals, defines relevant constraints, and does not describe planned features as implemented.
