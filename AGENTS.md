# Instructions for AI Contributors

## Product purpose
Web-agent is a local-first, model-independent coding agent runtime. External AI models generate plans, code, and commands. The runtime validates and executes structured actions on the user's macOS development environment. It must not require a local AI model.

## Non-negotiable principles
1. Separate AI reasoning from local execution.
2. Do not add a mandatory paid model API dependency.
3. Do not make consumer chat website scraping a required integration.
4. Use the documented JSON action protocol as the execution boundary.
5. Validate all input before execution.
6. Enforce workspace boundaries for file operations.
7. Require approval for risky operations.
8. Never claim success unless execution confirms it.
9. Persist task state and execution logs.
10. Prefer small, testable modules.

## Before making changes
- Read README.md and relevant files under docs/.
- Check the branch and working tree.
- Identify the requirement and acceptance criteria.
- Do not silently change an accepted architecture decision.
- Record conflicts and request a decision when needed.

## Implementation rules
- Use Python with type hints.
- Keep the core runtime independent of provider SDKs.
- Separate parsing, policy, scheduling, execution, and storage.
- Use explicit action types. Never execute natural-language instructions.
- Resolve filesystem paths and enforce workspace boundaries.
- Prefer subprocess argument arrays over shell strings.
- Capture exit code, stdout, stderr, duration, and status.
- Add tests for normal behavior, invalid input, boundary cases, and security failures.
- Avoid hidden background execution.
- Make state transitions explicit and auditable.

## Security rules
- Treat AI-generated content as untrusted.
- Never expose secrets in logs or feedback packages.
- Reject path traversal outside the configured workspace.
- Require approval for destructive, privileged, network-sensitive, or otherwise risky operations.
- Do not disable security controls to make a test pass.

## Documentation rules
Update relevant documentation when behavior or interfaces change. Record material architecture changes in docs/DECISIONS.md. Distinguish planned features from implemented features.

## Completion criteria
A change is complete only when acceptance criteria are met, relevant tests pass, security implications are reviewed, documentation is updated, and the final report lists files changed, tests run, and known limitations.
