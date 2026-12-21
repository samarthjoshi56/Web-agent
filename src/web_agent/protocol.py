import json
import re
from typing import Any

PROTOCOL_VERSION = "1.0"
ACTION_TYPES = {"read_file","write_file","create_directory","move_path","delete_path","run_command","git_status","git_diff","git_branch_list","git_branch_create","git_add","git_commit"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")

class ProtocolError(ValueError):
    pass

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
    if not isinstance(actions, list) or not actions:
        raise ProtocolError("actions must be a non-empty array.")
    seen=set()
    for a in actions:
        if not isinstance(a, dict): raise ProtocolError("Each action must be an object.")
        aid, kind = a.get("id"), a.get("type")
        if not isinstance(aid,str) or not ID_RE.fullmatch(aid) or aid in seen: raise ProtocolError(f"Invalid or duplicate action id: {aid!r}.")
        seen.add(aid)
        if kind not in ACTION_TYPES: raise ProtocolError(f"Unsupported action type: {kind!r}.")
        if not isinstance(a.get("args",{}),dict): raise ProtocolError(f"Action {aid}: args must be an object.")
        if not isinstance(a.get("depends_on",[]),list): raise ProtocolError(f"Action {aid}: depends_on must be an array.")
    graph={a["id"]:a.get("depends_on",[]) for a in actions}
    visiting=set(); done=set()
    def visit(n):
        if n in visiting: raise ProtocolError("Action dependency cycle detected.")
        if n in done: return
        visiting.add(n)
        for dep in graph[n]:
            if dep not in graph or dep == n: raise ProtocolError(f"Invalid dependency: {dep!r}.")
            visit(dep)
        visiting.remove(n); done.add(n)
    for n in graph: visit(n)
    return data
