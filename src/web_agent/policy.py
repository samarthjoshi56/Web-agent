import hashlib
import json
from typing import Any

AUTO = "automatic"
APPROVAL = "approval_required"
DENY = "denied"
READ_ONLY = {"read_file", "git_status", "git_diff", "git_branch_list"}
SAFE_COMMANDS = {"python", "python3", "pytest", "ruff", "git"}
SAFE_GIT = {"status", "diff", "branch", "log", "show"}


def classify(action: dict[str, Any]) -> tuple[str, str]:
    kind, args = action["type"], action.get("args", {})
    if kind in READ_ONLY or kind == "create_directory":
        return AUTO, "Read-only operation or workspace directory creation."
    if kind == "write_file":
        return AUTO, "New or workspace-scoped file write."
    if kind in {"move_path", "delete_path", "git_add", "git_commit", "git_branch_create"}:
        return APPROVAL, "This operation changes or removes project state."
    if kind == "run_command":
        argv = args.get("argv")
        if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
            return DENY, "Commands require argv: string[]."
        executable = argv[0].rsplit("/", 1)[-1]
        if executable not in SAFE_COMMANDS:
            return DENY, f"Executable {executable!r} is not in the command allowlist."
        if any(x in {";", "&&", "||", "|", ">", "<", "$("} for x in argv):
            return DENY, "Shell operators are not accepted."
        if executable == "git" and len(argv) > 1 and argv[1] in SAFE_GIT:
            return AUTO, "Read-only Git command."
        return APPROVAL, "Program execution can change files or access data. Approve this exact argv."
    return DENY, "No policy is defined for this action."


def approval_token(action: dict[str, Any]) -> str:
    payload = json.dumps(action, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()
