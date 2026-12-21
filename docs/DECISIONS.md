# Architecture Decision Record

New decisions must include context, options, rationale, consequences, and status.

## ADR-001: Separate AI reasoning from local execution
**Status:** Accepted

External AI models generate plans, code, and commands. Web-agent validates and executes structured instructions. The runtime must not require a local model.

**Consequences:** The protocol and execution engine are provider-neutral. The runtime cannot independently repair code unless new instructions are supplied.

## ADR-002: Coding agent as initial scope
**Status:** Accepted

The first product scope is filesystem, terminal, and Git operations. Browser automation and general desktop control are deferred.

## ADR-003: macOS first
**Status:** Accepted

Implement and validate on macOS first. Keep platform-specific behavior isolated, but do not delay the first release for other operating systems.

## ADR-004: Dual instruction handoff
**Status:** Accepted

Support JSON file import and paste-based handoff. Optional provider integrations may use supported interfaces. Consumer website scraping is not a required integration.

## ADR-005: Hybrid execution permissions
**Status:** Accepted

Automatically execute actions classified as safe. Require approval for risky actions. Deny actions that violate hard security rules. Policy decisions must be visible and testable.

## ADR-006: CLI and dashboard in the first usable release
**Status:** Revised and accepted

Provide both a CLI and a local dashboard. The CLI supports scripts and direct JSON-file execution. The dashboard provides chat/planner handoff, JSON file and paste import, execution visibility, approval prompts, task history, and AI feedback handoff.

**Rationale:** The user explicitly requested a dashboard as part of the first usable product. The dashboard remains local-only and does not automate consumer AI websites.

## ADR-007: JSON actions with Markdown explanations
**Status:** Accepted

Use structured JSON for executable actions and Markdown for human-readable explanations. The parser must keep them separate. Markdown code blocks never execute automatically.

## ADR-008: Python runtime and SQLite state
**Status:** Accepted

Use Python 3.11+ and SQLite for a lightweight local runtime. The initial package uses Typer, FastAPI, Pydantic, and pytest.

## ADR-009: Sequential execution in MVP
**Status:** Accepted

Execute actions sequentially while respecting dependencies. Defer parallel scheduling until ordering and recovery behavior are proven.

## ADR-010: No unbounded autonomous execution
**Status:** Accepted

The MVP uses explicit plan submission and result handoff. An AI can generate the next plan from execution feedback, but Web-agent does not run unbounded autonomous loops. Risky actions require exact approval.
