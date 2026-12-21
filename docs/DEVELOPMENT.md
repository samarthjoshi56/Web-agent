# Development Guide

## 1. Current status
The repository is in Phase 0. This document defines the intended workflow; it is not an installation guide for a working runtime.

## 2. Environment direction
Initial target: macOS, Python runtime, Git, pytest, and SQLite. Exact Python and macOS minimum versions will be selected in Phase 1.

## 3. Repository workflow
1. Read README.md, AGENTS.md, and relevant docs.
2. Check branch and working tree.
3. Identify phase, requirement, and acceptance criteria.
4. Create a focused branch.
5. Implement the smallest complete unit.
6. Add or update tests.
7. Run formatting, static checks, and tests.
8. Review security boundaries.
9. Update documentation.
10. Commit with a clear message.

## 4. Code quality
- Use type hints.
- Prefer small functions and explicit interfaces.
- Avoid global mutable state.
- Separate parsing, policy, scheduling, execution, and storage.
- Keep provider-specific code outside the core runtime.
- Use structured errors.
- Do not hide failures with broad exception handling.
- Do not silently retry side-effecting operations.

## 5. Testing
Cover expected behavior, invalid input, permission decisions, path boundaries, command timeouts, dependency ordering, interruption and recovery, and output redaction. Use temporary workspaces and controlled fixtures.

## 6. Documentation
Update docs when interfaces, action types, permission categories, state transitions, supported platforms, or limitations change. Record material decisions in DECISIONS.md.

## 7. Branching
Use focused branches such as feature/protocol-validation, feature/filesystem-executor, feature/terminal-executor, feature/git-executor, and fix/path-validation. Do not commit experimental work directly to main.

## 8. Release discipline
A release candidate requires passing tests, installation instructions, known limitations, security review, and reproducible version metadata.
