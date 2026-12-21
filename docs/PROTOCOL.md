# AI Instruction and Result Protocol

## 1. Purpose
The protocol defines how an external AI communicates proposed local operations to Web-agent. It is provider-neutral. Any model or user workflow can participate if it produces a valid package.

## 2. Package format
A package contains:
- protocol version
- unique task identifier
- task title
- Markdown explanation
- workspace selection mode
- execution behavior hints
- ordered or dependency-linked action list

Illustrative envelope (not the final JSON Schema):

```json
{
  "protocol_version": "1.0",
  "task_id": "task-unique-id",
  "title": "Create a FastAPI service",
  "explanation_markdown": "Create a minimal API and run its tests.",
  "workspace": {"mode": "selected_workspace"},
  "execution": {"failure_mode": "stop_dependents"},
  "actions": []
}
```

## 3. Action structure
Each action has a unique ID, registered action type, typed arguments, optional dependency IDs, and a concise description.

Illustrative action:

```json
{
  "id": "create-main",
  "type": "filesystem.write_file",
  "depends_on": [],
  "description": "Create the application entry point",
  "arguments": {
    "path": "app/main.py",
    "content": "from fastapi import FastAPI\napp = FastAPI()\n"
  }
}
```

Illustrative dependent action:

```json
{
  "id": "run-tests",
  "type": "terminal.run",
  "depends_on": ["create-main"],
  "description": "Run the project test suite",
  "arguments": {
    "argv": ["python", "-m", "pytest"],
    "working_directory": "."
  }
}
```

## 4. Initial action families
Filesystem: create_directory, read_file, write_file, update_file, move_path, delete_path.

Terminal: run. Prefer argv arrays over shell strings. Shell execution, pipes, redirects, expansion, and chaining require explicit policy support.

Git: status, diff, branch_list, branch_create, add, commit, and checkout/switch subject to approval. Remote operations, force operations, history rewriting, and destructive resets are excluded from MVP.

## 5. Dependency semantics
- Action IDs are unique within a package.
- Dependencies refer to actions in the same package.
- Dependencies are acyclic.
- An action is ready only after all dependencies succeed.
- Failed, denied, or skipped dependencies block dependent actions.
- MVP execution is sequential.

## 6. Trust model
All model-generated content is untrusted. Markdown is never executable. JSON structure grants no permission. AI risk labels are advisory. Local policy overrides package preferences. The runtime resolves paths and checks workspace boundaries itself. User approvals are recorded locally.

## 7. Result format
Each action result includes action ID, type, state, timestamps, duration, bounded output, exit code where relevant, structured error where relevant, and approval reference where relevant.

A task result includes task ID, protocol version, overall state, action results, summary, and feedback for the next AI iteration.

## 8. Error categories
Suggested categories: invalid_package, unsupported_protocol_version, unknown_action, invalid_arguments, dependency_error, permission_required, permission_denied, workspace_violation, command_failed, command_timeout, executor_error, interrupted, output_limit_exceeded.

The runtime reports errors. The external AI generates corrective instructions.

## 9. Versioning
Use semantic protocol versions. Reject unsupported major versions and unknown executable action types. Document breaking changes and maintain example packages for each supported version.

## 10. Paste handoff
The importer must identify a designated JSON package block, reject ambiguous multiple blocks unless the user selects one, parse JSON strictly, preserve Markdown separately, and display a preview before execution. It must not scrape browser sessions or infer executable commands from ordinary prose.
