# Autonomous mode

Web-agent can run an automatic plan/execute/feedback loop when an OpenAI-compatible chat-completions API is configured.

## Configure a provider

Set these environment variables in the same terminal before starting the server:

- `WEB_AGENT_MODEL_BASE_URL`: API base URL. For DeepSeek, use `https://api.deepseek.com/v1`. For a local Ollama server, use `http://127.0.0.1:11434/v1`.
- `WEB_AGENT_MODEL`: model identifier accepted by the provider, such as `deepseek-chat` or the name of an installed Ollama model.
- `WEB_AGENT_MODEL_API_KEY`: provider API key. This is required by hosted providers and can be omitted for local providers that do not require authentication.

Example for DeepSeek (enter your own key; do not commit it):

```bash
export WEB_AGENT_MODEL_BASE_URL="https://api.deepseek.com/v1"
export WEB_AGENT_MODEL="deepseek-chat"
read -s "WEB_AGENT_MODEL_API_KEY?DeepSeek API key: "
export WEB_AGENT_MODEL_API_KEY
web-agent serve
```

For Ollama, make sure the Ollama server is running and set the base URL and model name. No hosted API key is needed.

## Run a task

1. Start the dashboard with the provider variables set.
2. Enter the coding task once.
3. Click **Start autonomous agent**.
4. Web-agent requests a plan, validates it, executes permitted actions, and sends structured execution results back to the model.
5. The model returns another plan or a completion response. The loop stops at completion, an approval request, a provider/protocol error, or the configured iteration limit.

Risky actions still require exact user approval. After approval, Web-agent resumes the same task automatically.

## Command-line mode

You can run the autonomous agent without opening the dashboard:

```bash
web-agent agent "Inspect the project, run tests, fix failures, and verify the result." --workspace ~/WebAgentWorkspace
```

The agent can call installed command-line tools. Commands use argument arrays and run with shell execution disabled. Every terminal command requires approval for its exact arguments. This includes package installation, network tools, build tools, Git changes, and custom executables. The CLI displays the command and asks before it runs. Use `--max-steps` to change the planning iteration limit. Terminal commands use the workspace as `HOME` by default. Set `WEB_AGENT_COMMAND_HOME="$HOME"` before starting Web-agent when local tools such as `gh`, Docker, or cloud CLIs must use credentials and configuration from your normal home directory. Commands still require exact approval.

## Resume after interruption

Task context and pending approvals are saved in the local SQLite database. If the process stops while planning or executing, Web-agent marks the task as interrupted. Review the task action history before resuming. Then run:

```bash
web-agent resume TASK_ID --workspace ~/WebAgentWorkspace
```

The dashboard API also provides `POST /api/resume/{task_id}`. Pending approvals survive restarts. You can approve or reject an exact pending action. Recovery does not guarantee exactly-once execution: if the process stopped while a command was running, inspect the workspace before resuming to determine whether the command completed.

## Important limits

- The model provider controls API usage, billing, and rate limits. A consumer chat subscription does not automatically provide API access.
- The dashboard remains local-only. Do not expose it to a network.
- Autonomous run context and approvals are persisted in SQLite. An interrupted command can still have an uncertain outcome; inspect the workspace before resuming.
- The loop has a configurable iteration limit. The default is 20 planning iterations. Completion requires evidence IDs that refer to successful actions in the task journal. This checks traceability. It does not independently prove that the requested behavior is correct.
- Model output is untrusted and must pass the same protocol validation and execution policy as manually supplied plans.
