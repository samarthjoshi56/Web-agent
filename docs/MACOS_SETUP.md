# macOS installation troubleshooting

## Homebrew Python fails during venv creation

Symptoms can include:

- `python3 -m venv .venv` fails while running `ensurepip`.
- `pyexpat.cpython-313-darwin.so` reports a missing symbol named `_XML_SetAllocTrackerActivationThreshold`.
- Installing with a bare `pip` produces `externally-managed-environment`.

These errors occur before Web-agent is installed. The first two indicate a Python/Expat runtime problem. The third means pip is running outside a virtual environment.

## 1. Verify the selected interpreter

For Apple Silicon Homebrew, a versioned Python installation often lives under `/opt/homebrew/opt`. Example:

```bash
/opt/homebrew/opt/python@3.13/bin/python3.13 -c "import sys, pyexpat, ensurepip; print(sys.version); print('runtime OK')"
```

Do not continue until this command succeeds.

## 2. Repair Homebrew Python if pyexpat fails

```bash
brew update
brew install expat
brew reinstall python@3.13
```

Repeat the verification command above.

If the missing symbol persists, stop and inspect the current Homebrew issue and your exact macOS/Homebrew versions. Do not edit system libraries or Python extension binaries without confirming the matching upstream workaround.

Reference: https://github.com/Homebrew/homebrew-core/issues/277330

## 3. Create the project virtual environment

From the Web-agent repository root:

```bash
rm -rf .venv
/opt/homebrew/opt/python@3.13/bin/python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Always use `python -m pip` after activation. It selects pip for the active interpreter.

## 4. Verify

```bash
python -c "import sys; print(sys.executable)"
ruff check src tests
pytest
```

The first command must show a path inside the repository's `.venv` directory.

## 5. Start Web-agent

```bash
web-agent init ~/WebAgentWorkspace
cd ~/WebAgentWorkspace
web-agent serve
```

Open http://127.0.0.1:8765.

Never use `--break-system-packages` to install this project. Do not install dependencies into Homebrew's base interpreter.
