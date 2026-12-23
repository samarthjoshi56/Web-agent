import os
import re
import shutil
import signal
import subprocess
import threading
from pathlib import Path
from typing import Any

MAX_WRITE_BYTES = 5 * 1024 * 1024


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


def run_bounded(argv, cwd, env, timeout, output_limit):
    process = subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, shell=False,
                               start_new_session=(os.name == "posix"))
    stdout, stderr = bytearray(), bytearray()

    def drain(stream, buffer):
        while True:
            chunk = stream.read(4096)
            if not chunk:
                break
            buffer.extend(chunk)
            if len(buffer) > output_limit:
                del buffer[:-output_limit]

    out_thread = threading.Thread(target=drain, args=(process.stdout, stdout), daemon=True)
    err_thread = threading.Thread(target=drain, args=(process.stderr, stderr), daemon=True)
    out_thread.start()
    err_thread.start()
    timed_out = False
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        if os.name == "posix":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            process.kill()
        process.wait()
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    out_thread.join()
    err_thread.join()
    return {
        "exit_code": process.returncode,
        "stdout": bytes(stdout).decode("utf-8", errors="replace"),
        "stderr": bytes(stderr).decode("utf-8", errors="replace"),
        "timed_out": timed_out,
    }


class Executor:
    def __init__(self, workspace: Path, timeout=600, output_limit=20000):
        self.workspace = workspace.expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.output_limit = output_limit
        self.command_home = Path(os.getenv("WEB_AGENT_COMMAND_HOME", str(self.workspace))).expanduser()

    def path(self, value):
        if not isinstance(value, str) or not value:
            raise ExecutionError("A relative path is required.")
        candidate = Path(value).expanduser()
        if not candidate.is_absolute():
            candidate = self.workspace / candidate
        try:
            relative = candidate.relative_to(self.workspace)
        except ValueError as exc:
            raise ExecutionError("Path escapes workspace.") from exc
        if ".." in relative.parts:
            raise ExecutionError("Parent-directory traversal is not accepted.")
        cursor = self.workspace
        for part in relative.parts:
            if part in {"", "."}:
                continue
            cursor = cursor / part
            if cursor.is_symlink():
                raise ExecutionError("Symlink paths are not accepted.")
        resolved = candidate.resolve()
        if resolved != self.workspace and self.workspace not in resolved.parents:
            raise ExecutionError("Path escapes workspace.")
        if {".git", ".hg", ".svn"}.intersection(relative.parts):
            raise ExecutionError("Direct access to version-control metadata is blocked.")
        return resolved

    def run(self, action: dict[str, Any]):
        kind, args = action["type"], action.get("args", {})
        if kind == "read_file":
            path = self.path(args.get("path"))
            if sensitive_file(path):
                raise ExecutionError("Reading credential and private-key files is blocked.")
            if not path.is_file():
                raise ExecutionError("File not found.")
            with path.open("r", encoding="utf-8") as stream:
                content = stream.read(self.output_limit + 1)
            truncated = len(content) > self.output_limit
            return {"path": str(path), "content": redact(content[:self.output_limit]),
                    "truncated": truncated}
        if kind == "write_file":
            path = self.path(args.get("path"))
            content = args.get("content")
            if not isinstance(content, str):
                raise ExecutionError("content must be a string.")
            encoded = content.encode("utf-8")
            if len(encoded) > MAX_WRITE_BYTES:
                raise ExecutionError(f"File content exceeds {MAX_WRITE_BYTES} bytes.")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return {"path": str(path), "bytes_written": len(encoded)}
        if kind == "create_directory":
            path = self.path(args.get("path"))
            path.mkdir(parents=True, exist_ok=True)
            return {"path": str(path)}
        if kind in {"move_path", "delete_path"}:
            path = self.path(args.get("path"))
            if not path.exists():
                raise ExecutionError("Path does not exist.")
            if kind == "delete_path":
                shutil.rmtree(path) if path.is_dir() else path.unlink()
                return {"deleted": str(path)}
            destination = self.path(args.get("destination"))
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(destination))
            return {"moved": str(path), "destination": str(destination)}
        if kind == "run_command":
            argv = args.get("argv")
            if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
                raise ExecutionError("Use argv string array. Shell is disabled.")
            cwd = self.path(args.get("cwd", "."))
            timeout = min(max(int(args.get("timeout", self.timeout)), 1), self.timeout)
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                   "HOME": str(self.command_home), "LANG": "en_US.UTF-8", "CI": "1"}
            result = run_bounded(argv, cwd, env, timeout, self.output_limit)
            result["stdout"] = redact(result["stdout"])
            result["stderr"] = redact(result["stderr"])
            result["argv"] = argv
            return result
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
        result = run_bounded(["git", *argv], self.workspace,
                             {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                              "HOME": str(self.command_home), "LANG": "en_US.UTF-8", "CI": "1"},
                             self.timeout, self.output_limit)
        result["argv"] = ["git", *argv]
        result["stdout"] = redact(result["stdout"])
        result["stderr"] = redact(result["stderr"])
        return result
