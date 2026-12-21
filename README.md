# Web-agent

Web-agent is a local-first coding agent runtime. It connects an AI planner to a local workspace. The AI creates plans. Web-agent validates and executes JSON actions, applies permission rules, records results, and returns structured feedback for the next AI iteration.

The core runtime does not require a local model or an AI API key. An optional OpenAI-compatible chat-completions endpoint can generate plans inside the dashboard.

## Implemented

- Python package and CLI.
- Local web dashboard with task chat/handoff, JSON plan editor, execution output, workspace display, and recent task list.
- Versioned JSON protocol 1.0 and dependency-cycle validation.
- Sequential executor for workspace files, terminal commands, and selected Git operations.
- Policy classification: automatic, exact approval required, or denied.
- SQLite task/action journal.
- Optional OpenAI-compatible planner adapter.
- Pytest suite and GitHub Actions CI workflow.

## macOS setup

Requires Python 3.11 or newer.

```bash
git clone https://github.com/samarthjoshi56/Web-agent.git
cd Web-agent
git checkout docs/phase-0-architecture
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
web-agent init ~/WebAgentWorkspace
cd ~/WebAgentWorkspace
web-agent serve
```

Open http://127.0.0.1:8765. The server binds to loopback only. Start it from the directory that should be the execution workspace.

To run a JSON plan from the CLI:

```bash
web-agent run /path/to/task.json --workspace ~/WebAgentWorkspace
```

Example: [examples/hello-world.json](examples/hello-world.json).

## AI feedback cycle

1. Enter the coding goal in the dashboard.
2. If a planner provider is configured, the dashboard requests a JSON plan. Otherwise, use the displayed handoff instructions with ChatGPT or another AI.
3. Paste the JSON plan into the Action Plan panel and execute it.
4. Web-agent returns each action's status, stdout, stderr, exit code, or error as JSON.
5. Send the complete result to the AI. Ask it to continue from failed or blocked actions and not repeat completed side effects.
6. Paste and execute the next plan.

Optional provider variables:

- `WEB_AGENT_MODEL_BASE_URL`: OpenAI-compatible API base URL.
- `WEB_AGENT_MODEL`: model identifier.
- `WEB_AGENT_MODEL_API_KEY`: optional API key.

The dashboard does not automate consumer AI websites. Provider support uses a documented HTTP API format.

## Protocol

Each plan is a JSON object with:

- `protocol_version`: `1.0`.
- `task.goal`: non-empty task description.
- `actions`: ordered action list. Each action has a unique `id`, registered `type`, object `args`, and optional `depends_on` list.

Supported action types: `read_file`, `write_file`, `create_directory`, `move_path`, `delete_path`, `run_command`, `git_status`, `git_diff`, `git_branch_list`, `git_branch_create`, `git_add`, and `git_commit`.

Terminal commands require an argv array. Shell strings are not accepted. The initial command allowlist is intentionally narrow.

## Security and limitations

- File paths are resolved and checked against the selected workspace.
- Subprocesses run with `shell=False` and a restricted environment.
- Only registered action types execute.
- Destructive file operations and Git mutations require exact action approval.
- Unknown executables are denied.
- Output is bounded.
- The server is designed for one trusted local user. Do not expose it to a network.
- This is an initial implementation. Review code and test it in a disposable workspace before using important files. It is not yet a hardened production security boundary.

## Development

```bash
python -m pip install -e ".[dev]"
ruff check src tests
pytest
```

The current implementation is on branch `docs/phase-0-architecture`. Review the branch before merging it into `main`.
