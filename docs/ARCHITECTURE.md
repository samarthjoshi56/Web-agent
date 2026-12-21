# System Architecture

## 1. Overview
Web-agent is a local execution runtime. External AI systems generate plans. Web-agent validates and executes structured actions on the local machine. The runtime does not require or host a local AI model.

## 2. Logical architecture
```text
External AI / optional provider
        |
        | JSON plan / Markdown prompt
        v
CLI and local dashboard
        |
        v
Protocol parser and validator
        |
        v
Policy engine and exact approval
        |
        v
Sequential dependency scheduler
        |
        +--> Filesystem executor
        +--> Terminal executor
        +--> Git executor
        |
        v
Result collector and redactor
        |
        +--> SQLite task/action journal
        +--> Task progress API
        |
        v
Structured result / next AI prompt
```

## 3. Runtime components
- **CLI:** initialize workspaces, execute JSON files, request exact approval, and start the dashboard.
- **Dashboard:** chat/planner handoff, JSON paste and file import, task execution, per-action progress, approvals, task history, and result/prompt copy.
- **Provider adapter:** optional OpenAI-compatible chat-completions endpoint. Core execution does not require provider credentials.
- **Protocol:** validates protocol version, action IDs, action types, arguments, and dependency graph.
- **Policy:** classifies each action as automatic, approval-required, or denied.
- **Engine:** executes actions sequentially and blocks dependents when prerequisites fail or require approval.
- **Executors:** filesystem, terminal, and selected Git operations.
- **Store:** persists task and action states in SQLite.
- **Feedback:** returns bounded, heuristically redacted JSON results.

## 4. Source layout
```text
src/web_agent/
  api.py
  cli.py
  engine.py
  executor.py
  policy.py
  protocol.py
  provider.py
  store.py
  static/
    index.html
tests/
examples/
docs/
```

## 5. Execution lifecycle
1. User submits a JSON plan through the CLI or dashboard.
2. The protocol parser validates the task and all action arguments.
3. The dependency graph is checked for unknown IDs and cycles.
4. The engine records task state in SQLite.
5. Each action is classified by local policy.
6. The engine executes automatic actions and pauses risky actions for exact approval.
7. The scheduler blocks dependent actions when a prerequisite does not succeed.
8. The executor returns a bounded result or structured error.
9. The store records each action state.
10. The dashboard polls task details and displays progress.
11. The user sends the result to the AI planner.
12. The AI creates the next plan. The runtime does not run an unbounded autonomous loop.

## 6. State model
Task states include queued, running, approval_required, completed, failed, and awaiting_ai.

Action states include running, succeeded, failed, blocked, denied, and approval_required.

## 7. Scheduling
The MVP uses sequential execution. It rejects unknown dependencies, self-dependencies, and cycles. An action runs only after its dependencies succeed. Parallel execution is deferred.

## 8. Persistence
SQLite stores task metadata, status, action status, and JSON results. Pending approval tokens are currently in memory and do not survive server restart.

## 9. Platform strategy
macOS is the first target. The code uses Python and standard subprocess interfaces. Windows and Linux support require separate validation.

## 10. Quality attributes and limits
The runtime prioritizes deterministic action types, explicit risky-operation approval, workspace checks, and observable results. It is not yet a hardened security sandbox and does not provide crash recovery, cancellation, rollback, or live stdout/stderr streaming.
