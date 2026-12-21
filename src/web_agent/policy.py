import hashlib
import json
from typing import Any

AUTO = "automatic"
APPROVAL = "approval_required"
DENY = "denied"
READ_ONLY = {"read_file", "git_status", "git_diff", "git_branch_list"}
SAFE_COMMANDS = {
    "python", "python3", "pytest", "ruff", "git", "pip", "pip3", "uv",
    "node", "npm", "npx", "pnpm", "yarn", "bun", "cargo", "rustc",
    "swift", "xcodebuild", "make", "cmake", "clang", "clang++", "gcc",
    "g++", "go", "java", "javac", "brew", "curl", "wget", "tar", "unzip",
    "zip", "ls", "pwd", "find", "grep", "sed", "awk", "which", "tree"
}
DENIED_GIT = {"push", "reset", "rebase", "clean", "filter-branch", "filter-repo",
              "gc", "prune", "update-ref", "replace"}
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
        if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
            return DENY, "Commands require argv: string[]."
        executable = argv[0]
        if "/" in executable or "\\" in executable or executable not in SAFE_COMMANDS:
            return DENY, "Executable is not in the command allowlist. Executable paths are denied."
        if any(x in {";", "&&", "||", "|", ">", "<", "$("} for x in argv):
            return DENY, "Shell operators are not accepted."
        if executable == "git":
            if len(argv) > 1 and argv[1] in DENIED_GIT:
                return DENY, "This Git operation is excluded from the MVP."
            if argv == ["git", "status"] or argv == ["git", "diff"] or argv in (
                ["git", "branch"], ["git", "branch", "--list"]
            ):
                return AUTO, "Restricted read-only Git command."
            return APPROVAL, "Git command may change repository state. Approve this exact argv."
        return APPROVAL, "Program execution or network access requires approval for this exact argv."


def approval_token(action: dict[str, Any]) -> str:
    payload = json.dumps(action, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()
