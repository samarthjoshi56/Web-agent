import hashlib
import json
from typing import Any

AUTO = "automatic"
APPROVAL = "approval_required"
DENY = "denied"
READ_ONLY = {"read_file", "git_status", "git_diff", "git_branch_list"}
SENSITIVE_NAMES = {".env", ".netrc", ".npmrc", ".pypirc", "id_rsa", "id_ed25519",
                   "credentials", "credentials.json"}


def classify(action: dict[str, Any]) -> tuple[str, str]:
    kind, args = action["type"], action.get("args", {})
    if kind in READ_ONLY or kind == "create_directory":
        return AUTO, "Read-only operation or workspace directory creation."
    if kind == "write_file":
        name = str(args.get("path", "")).replace("\\", "/").rsplit("/", 1)[-1].lower()
        if name in SENSITIVE_NAMES or name.startswith(".env.") or name.endswith((".pem", ".key", ".p12", ".pfx")):
            return APPROVAL, "Writing a credential or private-key file requires approval."
        return AUTO, "New or workspace-scoped file write."
    if kind in {"move_path", "delete_path", "git_add", "git_commit", "git_branch_create"}:
        return APPROVAL, "This operation changes or removes project state."
    if kind == "run_command":
        argv = args.get("argv")
        if not isinstance(argv, list) or not argv or not all(
            isinstance(x, str) and x and "\x00" not in x for x in argv
        ):
            return DENY, "Commands require a non-empty argv string array without NUL bytes."
        if argv in (["git", "status"], ["git", "diff"], ["git", "branch"],
                    ["git", "branch", "--list"]):
            return AUTO, "Restricted read-only Git command."
        return APPROVAL, (
            "Terminal command execution requires approval for this exact argv. "
            "Commands run without a shell."
        )
    return DENY, "Unsupported action type."


def approval_token(action: dict[str, Any], task_id: str | None = None) -> str:
    payload = json.dumps({"task_id": task_id, "action": action}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()
