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
5. The model returns another plan or a completion response. The loop stops at completion, an approval request, a provider/protocol error, or the 12-iteration limit.

Risky actions still require exact user approval. After approval, Web-agent resumes the same task automatically.

## Important limits

- The model provider controls API usage, billing, and rate limits. A consumer chat subscription does not automatically provide API access.
- The dashboard remains local-only. Do not expose it to a network.
- The current autonomous run state is held in memory. Restarting the server interrupts an active run.
- The loop has a 12-iteration limit. It does not run indefinitely.
- Model output is untrusted and must pass the same protocol validation and execution policy as manually supplied plans.
