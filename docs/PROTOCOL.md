# AI Instruction and Result Protocol

## 1. Purpose
The protocol defines how an external AI or user submits proposed local operations to Web-agent. It is provider-neutral. Only validated JSON actions can request execution. Markdown is explanatory and is not executable.

## 2. Task package

The current protocol version is 1.0.

```json
{
  "protocol_version": "1.0",
  "task": {
    "id": "build-demo",
    "goal": "Create and test a small Python application"
  },
  "actions": [
    {
      "id": "write-main",
      "type": "write_file",
      "args": {
        "path": "main.py",
        "content": "print('hello')\n"
      }
    },
    {
      "id": "run-main",
      "type": "run_command",
      "depends_on": ["write-main"],
      "args": {
        "argv": ["python3", "main.py"],
        "cwd": ".",
        "timeout": 30
      }
    }
  ]
}
```

The machine-readable schema is [protocol-v1.schema.json](protocol-v1.schema.json). The runtime also performs argument-specific checks that are stricter than the generic JSON Schema.

## 3. Top-level fields
- `protocol_version`: must be the string `1.0`.
- `task`: object containing a non-empty `goal` and optional string `id`.
- `actions`: non-empty ordered array of action objects.

Each action has a unique `id`, registered `type`, object `args`, and optional `depends_on` string array. IDs use letters, numbers, underscore, period, and hyphen.

## 4. Registered action types

Filesystem:
- `read_file`: `path`.
- `write_file`: `path`, `content`.
- `create_directory`: `path`.
- `move_path`: `path`, `destination`.
- `delete_path`: `path`.

Terminal:
- `run_command`: `argv` string array, optional `cwd`, optional integer `timeout`.
- Shell strings, pipes, redirection, chaining, and command substitution are not supported.

Git:
- `git_status`, `git_diff`, `git_branch_list`.
- `git_branch_create`: `name`.
- `git_add`: non-empty `paths` string array.
- `git_commit`: non-empty `message`.

The terminal executable allowlist is in the policy module. Program execution requires approval. Remote pushes and destructive Git history operations are denied.

## 5. Dependency semantics
- Action IDs are unique within a task.
- Dependencies refer to actions in the same task.
- Self-dependencies, unknown IDs, and cycles are rejected.
- An action runs only after all dependencies succeed.
- Failed, denied, approval-pending, or blocked dependencies block dependent actions.
- Execution is sequential.

## 6. Trust and permission model
All AI-generated content is untrusted. JSON structure grants no permission. Local policy overrides AI instructions. Actions are classified as automatic, approval-required, or denied. Approval is bound to a hash of the exact action payload.

## 7. Result and feedback
The runtime returns protocol version, task ID, goal, task status, action results, and a feedback instruction. Action results include an ID, status, result payload or error, and approval token/action details when approval is required.

The dashboard stores task and action states in SQLite. It polls the task detail endpoint to show queued, running, succeeded, failed, blocked, and approval-required states.

## 8. Continuation
After execution, send the complete result to the AI planner. The planner must:
1. Preserve the original goal.
2. Inspect each action result and error.
3. Never repeat a completed side effect.
4. Create a new plan for failed or blocked work.
5. Wait for exact approval where required.

The MVP does not run an unbounded autonomous loop.

## 9. Versioning
Reject unsupported protocol versions and unknown action types. Breaking changes require a new protocol version, updated schema, migration notes, and compatibility tests.
