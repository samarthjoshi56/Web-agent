# Implementation status

## Implemented in this branch

- Python package and CLI entry points.
- Local FastAPI dashboard.
- Optional OpenAI-compatible chat-completions planner.
- JSON protocol 1.0 parser and dependency cycle checks.
- Sequential action execution.
- Workspace path checks.
- File operations, allowlisted argv command execution, and selected Git operations.
- Policy categories and one-time approval tokens.
- SQLite task/action journal.
- Test suite and GitHub Actions CI workflow.

## Current limitations

- No background autonomous loop. The AI planner and local runtime exchange plans and result JSON through the dashboard. The user must return results to the AI and submit the next plan. The optional configured planner can generate plans, but the runtime does not silently run unbounded AI iterations.
- Approval of an action returns its result. The planner must submit dependent actions in a new plan after inspecting that result.
- Command execution requires approval. The command allowlist is deliberately narrow.
- The dashboard is a local single-user interface. It has no authentication and must not be exposed to a network.
- Workspace path checks do not yet provide a hardened defense against concurrent symlink replacement (TOCTOU).
- There is no cancellation, live streaming, crash recovery, package installation workflow, or automatic rollback.
- CI results must be checked after the branch push. Local macOS installation and end-to-end testing remain required.

Do not treat this branch as production-hardened. Use a disposable workspace for initial testing.
