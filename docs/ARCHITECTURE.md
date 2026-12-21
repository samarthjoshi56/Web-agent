# System Architecture

## 1. Overview
Web-agent is a local execution runtime. External AI systems generate instructions. Web-agent validates and executes those instructions on the local machine. The runtime does not plan coding tasks or generate code.

## 2. Logical architecture
```text
External AI or user
  | JSON actions + Markdown explanation
  v
Input adapters (file / paste / optional supported provider)
  v
Parser and protocol validator
  v
Policy engine and preview
  v
Dependency scheduler
  v
Execution controller
  |-- Filesystem executor
  |-- Terminal executor
  |-- Git executor
  v
Result collector and redactor
  |-- SQLite task store
  |-- Feedback exporter
  v
External AI or user
```

## 3. Mandatory boundaries
- **Intelligence:** external AI decides what work is required and generates proposed actions.
- **Protocol:** only registered, validated action types can request execution. Markdown is explanatory only.
- **Policy:** the policy engine classifies actions as automatic, approval-required, or denied. Executors cannot bypass it.
- **Execution:** narrow executors perform typed operations. They do not interpret natural language.
- **Feedback:** results are structured, bounded, and redacted before export.

## 4. Runtime components
- CLI: user commands and approval prompts.
- Input adapters: JSON file, pasted package, optional supported provider interfaces.
- Parser: separates Markdown from structured actions.
- Validator: checks schema, IDs, action arguments, dependencies, and paths.
- Policy engine: classifies actions and evaluates approval.
- Scheduler: builds a dependency graph and selects ready actions.
- Execution controller: runs approved actions and handles timeout and cancellation.
- Executors: filesystem, terminal, and Git.
- State manager: tracks package and action state.
- Storage: persists task metadata and results in SQLite.
- Logger: records events and redacts sensitive values.
- Feedback exporter: creates machine-readable results and a Markdown report.

## 5. Proposed source layout
```text
src/web_agent/
  cli/
  core/
  protocol/
  policy/
  scheduler/
  executors/
    filesystem/
    terminal/
    git/
  adapters/
    importers/
    providers/
  feedback/
  storage/
  observability/
```

## 6. Execution lifecycle
1. User selects a workspace and supplies a package.
2. Adapter loads the package.
3. Parser separates Markdown and JSON.
4. Validator checks version, actions, IDs, dependencies, and path rules.
5. Policy engine classifies each action.
6. CLI previews actions and requests approval where required.
7. Scheduler selects actions whose dependencies succeeded.
8. Controller invokes the matching executor.
9. Executor returns a typed result.
10. State manager persists the result.
11. Scheduler continues, pauses, or skips blocked dependents.
12. Feedback exporter creates a report.

## 7. State model
Package states: imported, invalid, ready, running, awaiting_approval, partially_completed, completed, failed, cancelled.

Action states: pending, ready, awaiting_approval, running, succeeded, failed, skipped, denied, cancelled.

Persist state transitions. On restart, do not blindly repeat an action whose completion is uncertain.

## 8. Scheduling
The MVP uses a directed acyclic dependency graph and sequential execution.
- Reject unknown dependency IDs, self-dependencies, and cycles.
- Run an action only after all dependencies succeed.
- A failed or denied dependency blocks dependents.
- Independent actions may continue only when package policy allows it.
- Parallel execution is deferred.

## 9. Persistence
SQLite stores task metadata, workspace reference, protocol version, action definitions or safe references, state transitions, approval decisions, results, timestamps, and export metadata. Large outputs may be stored as bounded local files referenced by SQLite. Do not persist secrets in plain-text logs.

## 10. Platform strategy
Implement and validate on macOS first. Isolate platform-specific behavior. Windows and Linux are future work.

## 11. Quality attributes
Deterministic execution, explicit control of risky operations, recoverable task state, useful redacted feedback, and minimal core dependencies.
