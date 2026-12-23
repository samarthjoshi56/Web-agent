# Web-agent

Web-agent is a local-first coding agent runtime. It connects an AI planner to a local workspace. The AI creates plans. Web-agent validates and executes JSON actions, applies permission rules, records results, and returns structured feedback for the next AI iteration.

The core runtime does not require a local model or an AI API key. An optional OpenAI-compatible chat-completions endpoint can generate plans inside the dashboard.

## Implemented

- Python 3.11+ package and CLI.
- Local dashboard with chat/planner handoff, JSON paste and file import, approval prompts, live per-action status, execution results, and task history.
- Copy-ready prompts and execution-result handoff to an external AI.
- Versioned JSON protocol 1.0 with argument and dependency validation.
- Sequential filesystem, argv-only terminal, and selected Git executors.
- Automatic, exact-approval, and denied policy outcomes.
- Workspace boundary checks, Git metadata protection, credential-file read blocks, and heuristic output redaction.
- SQLite task/action journal.
- Optional OpenAI-compatible planner adapter with autonomous plan/execute/feedback mode.
- Direct CLI autonomous mode with approval prompts for terminal commands and other risky actions.
- Pytest suite and GitHub Actions CI workflow.

## macOS setup

Requires Python 3.11 or newer. On macOS with Homebrew, use a working Homebrew Python installation. Use the same interpreter for virtual-environment creation and all package commands. Do not install project packages into Homebrew's base Python environment.

```bash
git clone https://github.com/samarthjoshi56/Web-agent.git
cd Web-agent
git checkout feature/full-commandline-agent

# Select and verify the interpreter. This example uses Homebrew Python 3.13.
PYTHON=/opt/homebrew/opt/python@3.13/bin/python3.13
"$PYTHON" -c "import sys, pyexpat, ensurepip; print(sys.version); print('Python runtime OK')"

# Create an isolated project environment.
"$PYTHON" -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

# Verify the install.
ruff check src tests
pytest

# Use a separate directory as the agent's workspace.
web-agent init ~/WebAgentWorkspace
cd ~/WebAgentWorkspace
web-agent serve
```

If importing `pyexpat` fails or virtual-environment creation reports an `ensurepip` error, stop. Do not install packages globally or use `--break-system-packages`. Repair the Python installation first. See [macOS troubleshooting](docs/MACOS_SETUP.md).

Open http://127.0.0.1:8765. The server binds to loopback only. Start it from the directory that should be the execution workspace.

To run an autonomous task directly from the CLI:

```bash
web-agent agent "Inspect the project, run its tests, fix failures, and verify the result." --workspace ~/WebAgentWorkspace
web-agent tasks
web-agent status TASK_ID
web-agent resume TASK_ID --workspace ~/WebAgentWorkspace
```

To run a manually prepared JSON plan, use `web-agent run /path/to/task.json --workspace ~/WebAgentWorkspace`. Risky actions require an exact confirmation in the CLI or dashboard. Example: [examples/hello-world.json](examples/hello-world.json).

## Autonomous CLI mode

Configure an OpenAI-compatible model API using the environment variables below, then run `web-agent agent "your task"`. The agent plans, runs command-line tools, reads their output, and continues until it reports completion or reaches its iteration limit. It asks for approval before every terminal command.

## AI feedback cycle

1. Enter the coding goal in the dashboard.
2. If a planner provider is configured, the dashboard requests a JSON plan. Otherwise, copy the generated prompt to ChatGPT or another AI.
3. Paste the AI's JSON plan or import its JSON file.
4. Web-agent executes eligible actions and displays per-action progress.
5. Review the result JSON. Send it to the configured planner or copy the follow-up prompt to the external AI.
6. Submit the next plan. Completed side effects must not be repeated.

Optional provider variables:

- `WEB_AGENT_MODEL_BASE_URL`: OpenAI-compatible API base URL.
- `WEB_AGENT_MODEL`: model identifier.
- `WEB_AGENT_MODEL_API_KEY`: optional API key.\n- `WEB_AGENT_DATA_DIR`: optional directory for the shared CLI/dashboard SQLite database.\n- `WEB_AGENT_COMMAND_HOME`: optional home directory for terminal tools. Defaults to the selected workspace; set it to your normal home directory when authenticated local CLI tools need their existing configuration.

The dashboard does not automate consumer AI websites. Provider support uses a documented HTTP API format. ChatGPT subscriptions do not automatically provide API access.

## Protocol

Each plan is a JSON object with `protocol_version: "1.0"`, a non-empty `task.goal`, and an ordered `actions` array. Each action has a unique `id`, registered `type`, object `args`, and optional `depends_on` list.

Supported action types: `read_file`, `write_file`, `create_directory`, `move_path`, `delete_path`, `run_command`, `git_status`, `git_diff`, `git_branch_list`, `git_branch_create`, `git_add`, and `git_commit`.

Terminal commands can use any installed executable, including absolute executable paths. Commands use argv arrays and run with shell execution disabled by default. If a task needs pipes or shell syntax, the agent can request an explicit command such as `bash -lc "..."`; that exact command still requires approval. All terminal commands require approval before execution. The agent can therefore use project-specific tools and command-line programs without a fixed executable allowlist. Use `web-agent tasks` to list tasks, `web-agent status TASK_ID` to inspect one, and `web-agent resume TASK_ID` to continue a saved task after reviewing its action history. Run IDs and pending approval requests are stored in SQLite. If a process stops during a command, check whether that command completed before you resume.

## Security and limitations

- File paths are resolved and checked against the selected workspace.
- Direct access to Git metadata and common credential/private-key files is blocked.
- Subprocesses use `shell=False` and a restricted environment.
- Command output is bounded and common secret patterns are redacted.
- Destructive file operations, overwrites, Git mutations, and all terminal commands require exact approval.
- The dashboard is a single-user local interface. It has no authentication and must not be exposed to a network.
- This is an initial implementation, not a production-hardened security boundary. Path checks do not yet eliminate concurrent symlink race conditions. Agent context and pending approvals are persisted in SQLite. A restart marks in-flight work as interrupted; resume is explicit because a command may have completed before the process stopped. Recovery does not guarantee exactly-once execution. There is no rollback.
- Autonomous runs have a configurable iteration limit. The default is 20 planning iterations. Completion requires evidence IDs that refer to successful actions in the task journal. This checks traceability; it does not independently prove that the requested behavior is correct.

## Development

```bash
python -m pip install -e ".[dev]"
ruff check src tests
pytest
```

See [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md) for current limitations. The autonomous CLI work is on branch `feature/full-commandline-agent` and depends on `feature/autonomous-agent-loop`. Review PRs #2 and #3 before merging into `main`.
