import json
import re
from typing import Any

PROTOCOL_VERSION = "1.0"
ACTION_TYPES = {"read_file", "write_file", "create_directory", "move_path", "delete_path",
                "run_command", "git_status", "git_diff", "git_branch_list",
                "git_branch_create", "git_add", "git_commit"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")


class ProtocolError(ValueError):
    pass


def _required_string(args, key, action_id):
    value = args.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ProtocolError(f"Action {action_id}: args.{key} must be a non-empty string.")


def _validate_args(action):
    aid, kind, args = action["id"], action["type"], action.get("args", {})
    if kind in {"read_file", "write_file", "create_directory", "move_path", "delete_path"}:
        _required_string(args, "path", aid)
    if kind == "write_file" and not isinstance(args.get("content"), str):
        raise ProtocolError(f"Action {aid}: args.content must be a string.")
    if kind == "move_path":
        _required_string(args, "destination", aid)
    if kind == "run_command":
        argv = args.get("argv")
        if not isinstance(argv, list) or not argv or not all(isinstance(x, str) and x for x in argv):
            raise ProtocolError(f"Action {aid}: args.argv must be a non-empty string array.")
        if "cwd" in args and not isinstance(args["cwd"], str):
            raise ProtocolError(f"Action {aid}: args.cwd must be a string.")
        if "timeout" in args and (not isinstance(args["timeout"], int) or isinstance(args["timeout"], bool)):
            raise ProtocolError(f"Action {aid}: args.timeout must be an integer.")
    if kind == "git_branch_create":
        _required_string(args, "name", aid)
    if kind == "git_add":
        paths = args.get("paths")
        if not isinstance(paths, list) or not paths or not all(isinstance(x, str) and x for x in paths):
            raise ProtocolError(f"Action {aid}: args.paths must be a non-empty string array.")
    if kind == "git_commit":
        _required_string(args, "message", aid)


def parse_task(raw: str | dict[str, Any]) -> dict[str, Any]:
    try:
        data = json.loads(raw) if isinstance(raw, str) else raw
    except json.JSONDecodeError as exc:
        raise ProtocolError(f"Invalid JSON: {exc}") from exc
    if not isinstance(data, dict) or data.get("protocol_version") != PROTOCOL_VERSION:
        raise ProtocolError("Expected a JSON object with protocol_version 1.0.")
    task, actions = data.get("task"), data.get("actions")
    if not isinstance(task, dict) or not isinstance(task.get("goal"), str) or not task["goal"].strip():
        raise ProtocolError("task.goal must be a non-empty string.")
    if "id" in task and (not isinstance(task["id"], str) or not task["id"].strip()):
        raise ProtocolError("task.id must be a non-empty string.")
    if not isinstance(actions, list) or not actions:
        raise ProtocolError("actions must be a non-empty array.")
    seen = set()
    for action in actions:
        if not isinstance(action, dict):
            raise ProtocolError("Each action must be an object.")
        aid, kind = action.get("id"), action.get("type")
        if not isinstance(aid, str) or not ID_RE.fullmatch(aid) or aid in seen:
            raise ProtocolError(f"Invalid or duplicate action id: {aid!r}.")
        seen.add(aid)
        if not isinstance(kind, str) or kind not in ACTION_TYPES:
            raise ProtocolError(f"Unsupported action type: {kind!r}.")
        if not isinstance(action.get("args", {}), dict):
            raise ProtocolError(f"Action {aid}: args must be an object.")
        deps = action.get("depends_on", [])
        if not isinstance(deps, list) or not all(isinstance(x, str) for x in deps):
            raise ProtocolError(f"Action {aid}: depends_on must be a string array.")
        _validate_args(action)
    graph = {a["id"]: a.get("depends_on", []) for a in actions}
    visiting, done = set(), set()

    def visit(node):
        if node in visiting:
            raise ProtocolError("Action dependency cycle detected.")
        if node in done:
            return
        visiting.add(node)
        for dep in graph[node]:
            if dep not in graph or dep == node:
                raise ProtocolError(f"Invalid dependency: {dep!r}.")
            visit(dep)
        visiting.remove(node)
        done.add(node)

    for node in graph:
        visit(node)
    return data
