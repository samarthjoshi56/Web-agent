# Security Model

## 1. Objective
Web-agent executes untrusted AI-generated instructions on the user's computer. It must reduce unintended access, destructive changes, secret disclosure, and uncontrolled command execution.

## 2. Threat model
Treat all external model output as untrusted. Threats include path traversal, symlink escape, unsafe commands, accidental overwrites/deletes, secret exposure, untrusted dependency installation, network transfer of local data, prompt injection, excessive output, long-running processes, and repeated execution after interruption.

## 3. Implemented boundaries
- **Workspace:** file paths must remain inside the configured workspace. Parent traversal, symlink components, and direct version-control metadata paths are rejected.
- **Action:** only registered action types are accepted.
- **Permission:** local policy classifies actions as automatic, approval-required, or denied.
- **Process:** commands use argv arrays and `shell=False`. The process receives a restricted environment.
- **Data:** output is bounded and common secret patterns are redacted. Common credential file names and credential directories are blocked for direct file reads.

## 4. Current permission policy

### Automatic
- Read a non-sensitive file inside the workspace.
- Create a workspace directory.
- Create a new, ordinary workspace file.
- Run restricted read-only Git status, diff, or branch-list commands.

### Approval required
- Overwrite an existing file.
- Write credential or private-key file names.
- Move or delete paths.
- Modify the Git index or create commits.
- Create a branch.
- Run an allowlisted program, test command, package manager, compiler, build tool, or network client.
- Run Git commands outside the restricted read-only set.

### Denied
- Unknown executables and executable paths.
- Shell strings, command chaining, pipes, redirection, and substitution.
- Direct remote Git push and destructive Git history operations excluded from the MVP.
- Paths outside the workspace, parent traversal, symlink components, and direct Git metadata paths.
- Direct reads of common credential and private-key files.

Approval applies only to the exact action payload. It does not approve later AI-generated actions.

## 5. Command execution
- Commands require an argv string array.
- The shell is disabled.
- Only named allowlisted executables are accepted.
- Program execution requires approval.
- The working directory must remain in the workspace.
- Timeouts and output limits apply.
- The process receives only a small environment set.
- Side-effecting commands are not automatically retried.

Approval does not make an arbitrary program safe. Review the exact command and arguments before approval.

## 6. Filesystem
- Resolve paths and verify workspace containment.
- Reject symlink path components.
- Reject direct access to `.git`, `.hg`, and `.svn`.
- Require approval for overwrite, move, and delete.
- Block direct reads of common credential and private-key paths.
- Apply heuristic redaction to file content and command output before returning it.

The current implementation does not eliminate time-of-check/time-of-use races. It is not a hardened filesystem sandbox.

## 7. Approval and persistence
Approval tokens are hashes of exact action payloads. Pending approval tokens are stored in memory and are lost when the server restarts. The task/action journal is stored in local SQLite.

## 8. Privacy and network
- The dashboard binds to loopback by default.
- The dashboard has no authentication. Do not expose it to a network.
- Project files are not sent to a model provider by default.
- Provider calls contain the user message and supplied conversation context only.
- Inspect feedback before sending it to an external AI.

## 9. Known security limitations
- Secret redaction is heuristic and cannot detect every credential format.
- An approved process can read or modify files available to the current OS user.
- Path checks do not eliminate concurrent symlink replacement.
- There is no sandbox, privilege isolation, rollback, cancellation, or crash recovery.
- Use a disposable workspace until local security testing is complete.

## 10. Security acceptance still required
Test path traversal, symlink escape, unknown actions, invalid dependencies, approval gating, denied commands, timeouts, output limits, secret redaction, and interruption without blind re-execution. Perform a separate macOS security review before production use.
