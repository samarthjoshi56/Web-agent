# Implementation status

## Implemented in this branch

- Python 3.11+ package and CLI entry points with exact-action approval prompts.
- Local FastAPI dashboard with chat handoff and optional OpenAI-compatible planner.
- JSON plan import by paste and file.
- Copy-ready prompts and execution-result handoff to an AI planner.
- Versioned JSON protocol 1.0 with action argument and dependency validation.
- Background task execution with polled per-action progress.
- Sequential action execution with dependency blocking.
- Workspace path checks and direct Git metadata path protection.
- Filesystem operations, argv-only terminal execution, and selected Git operations.
- Automatic, exact-approval, and denied policy outcomes.
- Approval tokens tied to exact action payloads.
- SQLite task/action journal.
- Bounded command output and heuristic credential redaction.
- Blocking reads of common credential and private-key file names and directories.
- Pytest suite and GitHub Actions CI workflow.

## Current limitations

- The feedback loop is user-mediated. The dashboard can prepare the next prompt or call a configured OpenAI-compatible endpoint, but it does not run an unbounded autonomous loop.
- Approval of an action returns its result. The planner must submit dependent actions in a new plan after inspecting that result.
- Command execution, Git mutations, destructive file operations, and overwrites require approval. The command allowlist is deliberately narrow.
- The dashboard is a local single-user interface. It has no authentication and must not be exposed to a network.
- Workspace path checks do not yet provide a hardened defense against concurrent symlink replacement (TOCTOU).
- Approval tokens are held in memory and are lost when the server restarts.
- There is no cancellation, live stdout/stderr streaming, crash recovery, package installation workflow, or automatic rollback.
- Secret redaction is heuristic. It is not a guarantee that every secret format is detected.
- GitHub Actions run 92 passed for code commit 14f034f on Ubuntu with Python 3.12. The workflow installed the package, passed Ruff, and passed pytest. Local macOS installation and end-to-end testing remain required.

Do not treat this branch as production-hardened. Use a disposable workspace for initial testing.
