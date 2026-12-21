import hashlib
import json
from typing import Any

AUTO="automatic"; APPROVAL="approval_required"; DENY="denied"
READ_ONLY={"read_file","git_status","git_diff","git_branch_list"}
SAFE_COMMANDS={"python","python3","pytest","ruff","git"}
SAFE_GIT={"status","diff","branch","log","show"}

def classify(action: dict[str,Any]) -> tuple[str,str]:
    kind,args=action["type"],action.get("args",{})
    if kind in READ_ONLY or kind in {"create_directory","write_file"}: return AUTO,"Read-only or workspace-scoped file operation."
    if kind in {"move_path","delete_path","git_add","git_commit","git_branch_create"}: return APPROVAL,"This operation changes or removes project state."
    if kind=="run_command":
        argv=args.get("argv")
        if not isinstance(argv,list) or not argv or not all(isinstance(x,str) for x in argv): return DENY,"Commands require argv: string[]."
        exe=argv[0].rsplit("/",1)[-1]
        if exe not in SAFE_COMMANDS: return DENY,f"Executable {exe!r} is not allowed."
        if exe=="git" and (len(argv)<2 or argv[1] not in SAFE_GIT): return APPROVAL,"Git mutation requires approval."
        if any(x in {";","&&","||","|",">","<","$("} for x in argv): return DENY,"Shell operators are not accepted."
        if exe in {"python","python3"} and len(argv)>1 and argv[1]=="-c": return APPROVAL,"Inline Python requires approval."
        return AUTO,"Allowlisted command with explicit arguments."
    return DENY,"No policy exists for this action."

def approval_token(action):
    return hashlib.sha256(json.dumps(action,sort_keys=True,separators=(",",":")).encode()).hexdigest()
