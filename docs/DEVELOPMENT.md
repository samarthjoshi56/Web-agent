# Development Guide

## 1. Current status
The repository contains an initial working implementation on the feature branch. Use the installation instructions in README.md. The runtime is not production-hardened.

## 2. Environment
- macOS is the first target.
- Python 3.11 or newer.
- Git.
- SQLite (included with Python).
- Development tools: pytest and Ruff.

## 3. Install development dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## 4. Validation
```bash
ruff check src tests
pytest
```

## 5. Repository workflow
1. Read README.md, AGENTS.md, and relevant docs.
2. Check branch and working tree.
3. Identify the requirement and acceptance criteria.
4. Create a focused branch.
5. Implement the smallest complete unit.
6. Add or update tests.
7. Run static checks and tests.
8. Review security boundaries.
9. Update documentation.
10. Commit with a clear message.

## 6. Code quality
- Use type hints.
- Prefer small functions and explicit interfaces.
- Separate parsing, policy, scheduling, execution, and storage.
- Keep provider-specific code outside the core runtime.
- Use structured errors.
- Do not silently retry side-effecting operations.
- Keep the local dashboard bound to loopback.

## 7. Testing
Cover expected behavior, invalid input, permission decisions, path boundaries, command timeouts, dependency ordering, approval behavior, interruption and recovery, and output redaction. Use temporary workspaces and controlled fixtures.

## 8. Release discipline
A release candidate requires passing tests, macOS end-to-end validation, installation instructions, known limitations, security review, and reproducible version metadata.
