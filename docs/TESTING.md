# Test Strategy

## 1. Objective
Verify that Web-agent parses packages correctly, executes only permitted operations, preserves task state, and reports accurate results.

## 2. Test levels
- **Unit:** parser, schema validator, path resolver, policy engine, dependency graph, state transitions, redactor, result serializer.
- **Integration:** import to validation, validation to preview, scheduler to executor, executor to state store, result to feedback export.
- **Security:** path traversal, symlink escape, unknown actions, invalid arguments, shell metacharacters, unauthorized overwrite, denied operations, secret-like output, oversized output, timeout, interruption.
- **End-to-end:** use a temporary workspace to import, validate, preview, approve, create files, run a bounded test command, inspect Git, and export results.

## 3. Isolation
- Never use the developer's real project as a test workspace.
- Use temporary directories.
- Core unit tests must not require network access.
- Tests must not require an AI provider or API key.
- Do not use real credentials.
- Mock provider adapters.
- Ensure cleanup cannot delete paths outside temporary workspaces.

## 4. Determinism
Core protocol, policy, and scheduler tests must be deterministic and must not depend on model output or network availability.

## 5. Required coverage
| Area | Required checks |
|---|---|
| Protocol | valid, malformed, unsupported version |
| Actions | known, unknown, missing fields |
| Dependencies | valid order, missing ID, cycle |
| Filesystem | create, read, update, overwrite approval, traversal |
| Terminal | success, non-zero exit, timeout, output cap |
| Git | status, diff, commit approval, invalid repository |
| Policy | automatic, approval-required, denied |
| State | persistence, restart, uncertain operation |
| Feedback | correct results, redaction, size limits |

## 6. Acceptance
A phase is not complete based only on happy-path tests. Negative and security tests must also pass.
