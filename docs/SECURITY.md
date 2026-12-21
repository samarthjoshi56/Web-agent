# Security Model

## 1. Objective
Web-agent executes untrusted AI-generated instructions on a user's computer. It must prevent unintended access, destructive changes, secret disclosure, and uncontrolled command execution.

## 2. Threat model
Treat all external model output as untrusted. Threats include path traversal, unsafe shell commands, accidental overwrites/deletes, secret exposure, untrusted dependency installation, network transfer of local data, privilege escalation, prompt-injected repository content, excessive output, long-running processes, and repeated execution after interruption.

## 3. Security boundaries
- **Workspace:** user selects a workspace; file operations must resolve inside it after normalization and symlink checks.
- **Action:** only registered action types execute.
- **Permission:** policy classifies actions as automatic, approval-required, or denied.
- **Process:** commands run as the current user without automatic privilege escalation.
- **Data:** logs and feedback redact likely secrets.

## 4. Initial permission policy
This is a baseline. Exact command allowlists must be implemented and tested.

### Usually automatic, subject to validation
- Read files and list directories inside workspace.
- Create a new file or directory inside workspace.
- Produce Git status or diff.
- Run explicitly allowlisted, bounded local test commands.

### Approval required
- Overwrite existing files.
- Move or delete files.
- Install or update dependencies.
- Run shell commands or commands with network access.
- Modify the Git index or create commits.
- Change branches or working-tree state.
- Execute scripts not already approved.
- Access paths outside the workspace.
- Start long-running background processes.

### Denied by default
- Privilege escalation.
- Reading credential stores or private key material.
- Exfiltrating workspace data.
- Disabling security controls.
- Unbounded destructive commands.
- Commands targeting system-critical paths.
- Attempts to escape workspace or policy boundaries.

A command name alone does not prove safety. Arguments, working directory, environment, and effects matter.

## 5. Command execution
- Prefer argv arrays over shell strings.
- Use a fixed working directory.
- Do not inherit unnecessary environment variables.
- Apply timeouts and output limits.
- Capture exit status and duration.
- Do not run with elevated privileges.
- Require approval for shell metacharacters, pipelines, redirection, substitution, and chaining.
- Do not automatically retry side-effecting commands.

## 6. Filesystem
- Resolve paths before use.
- Reject traversal outside workspace.
- Check symlink resolution.
- Use atomic writes where practical.
- Require approval for overwrite and delete.
- Do not follow symlinks outside workspace without explicit policy support and approval.

## 7. Approval
Show exact action type, paths or command arguments, working directory, expected effect, and risk reason. Approval applies only to that exact action and its arguments, not future model-generated actions.

## 8. Privacy
- Store logs locally.
- Redact likely secrets before persistence and export.
- Bound output size.
- Do not send project files to a provider by default.
- Let the user inspect feedback before transfer.
- Do not store provider credentials in task packages.

## 9. Recovery and audit
Persist state before and after execution. After interruption, mark uncertain side-effecting operations for inspection rather than automatically rerunning them. Audit package import, validation, policy, approvals, execution, results, cancellation, and recovery.

## 10. Security acceptance
Test path traversal, symlink escape, unknown actions, invalid dependencies, approval gating, denied commands, timeouts, output limits, secret redaction, and interruption without blind re-execution.
