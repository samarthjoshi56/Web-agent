import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

class ExecutionError(RuntimeError):
    pass


def redact(text: str) -> str:
    text = re.sub(r"(?i)authorization:\s*bearer\s+\S+", "Authorization: Bearer [REDACTED]", text)
    text = re.sub(r"(?i)(api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret)\s*[:=]\s*\S+", "[REDACTED]", text)
    return re.sub(r"\bsk-[A-Za-z0-9_-]{16,}\b", "[REDACTED]", text)

def sensitive_file(path: Path) -> bool:
    name = path.name.lower()
    if {".ssh", ".aws", ".azure", ".gnupg"}.intersection(part.lower() for part in path.parts):
        return True
    return (name == ".env" or name.startswith(".env.") or
            name in {".netrc", ".npmrc", ".pypirc", "id_rsa", "id_ed25519",
                     "credentials", "credentials.json"} or
            path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"})


class Executor:
    def __init__(self, workspace: Path, timeout=120, output_limit=20000):
        self.workspace = workspace.expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.output_limit = output_limit

    def path(self, value):
        if not isinstance(value, str) or not value:
            raise ExecutionError("A relative path is required.")
        p = (self.workspace / value).resolve()
        if p != self.workspace and self.workspace not in p.parents:
            raise ExecutionError("Path escapes workspace.")
        relative = p.relative_to(self.workspace)
        if ".git" in relative.parts or ".hg" in relative.parts or ".svn" in relative.parts:
            raise ExecutionError("Direct access to version-control metadata is blocked.")
        return p

    def run(self, action: dict[str, Any]):
        kind, args = action["type"], action.get("args", {})
        if kind == "read_file":
            p = self.path(args.get("path"))
            if sensitive_file(p):
                raise ExecutionError("Reading credential and private-key files is blocked.")
            if not p.is_file():
                raise ExecutionError("File not found.")
            content = p.read_text(encoding="utf-8")[:self.output_limit]
            return {"path": str(p), "content": redact(content)}
        if kind == "write_file":
            p = self.path(args.get("path"))
            content = args.get("content")
            if not isinstance(content, str):
                raise ExecutionError("content must be a string.")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            return {"path": str(p), "bytes_written": len(content.encode())}
        if kind == "create_directory":
            p = self.path(args.get("path"))
            p.mkdir(parents=True, exist_ok=True)
            return {"path": str(p)}
        if kind in {"move_path", "delete_path"}:
            p = self.path(args.get("path"))
            if not p.exists():
                raise ExecutionError("Path does not exist.")
            if kind == "delete_path":
                shutil.rmtree(p) if p.is_dir() else p.unlink()
                return {"deleted": str(p)}
            dest = self.path(args.get("destination"))
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(dest))
            return {"moved": str(p), "destination": str(dest)}
        if kind == "run_command":
            argv = args.get("argv")
            if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
                raise ExecutionError("Use argv string array. Shell is disabled.")
            cwd = self.path(args.get("cwd", "."))
            timeout = min(max(int(args.get("timeout", self.timeout)), 1), self.timeout)
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                   "HOME": str(self.workspace), "LANG": "en_US.UTF-8", "CI": "1"}
            result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True,
                                    timeout=timeout, shell=False, check=False)
            return {"argv": argv, "exit_code": result.returncode,
                    "stdout": redact(result.stdout[-self.output_limit:]),
                    "stderr": redact(result.stderr[-self.output_limit:])}
        if kind.startswith("git_"):
            return self.git(kind, args)
        raise ExecutionError(f"Unsupported action: {kind}")

    def git(self, kind, args):
        mapping = {"git_status": ["status", "--short", "--branch"],
                   "git_diff": ["diff", "--"], "git_branch_list": ["branch", "--list"],
                   "git_branch_create": ["branch", str(args.get("name", ""))],
                   "git_add": ["add", "--", *args.get("paths", [])],
                   "git_commit": ["commit", "-m", str(args.get("message", ""))]}
        argv = mapping[kind]
        if kind == "git_branch_create" and not args.get("name"):
            raise ExecutionError("Branch name required.")
        if kind == "git_commit" and not args.get("message"):
            raise ExecutionError("Commit message required.")
        result = subprocess.run(["git", *argv], cwd=self.workspace, capture_output=True,
                                text=True, timeout=self.timeout, shell=False, check=False)
        return {"argv": ["git", *argv], "exit_code": result.returncode,
                "stdout": redact(result.stdout[-self.output_limit:]),
                "stderr": redact(result.stderr[-self.output_limit:])}
