import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

class ExecutionError(RuntimeError): pass

class Executor:
    def __init__(self,workspace:Path,timeout=120,output_limit=20000):
        self.workspace=workspace.expanduser().resolve(); self.workspace.mkdir(parents=True,exist_ok=True)
        self.timeout=timeout; self.output_limit=output_limit
    def path(self,value):
        if not isinstance(value,str) or not value: raise ExecutionError("A relative path is required.")
        p=(self.workspace/value).resolve()
        if p!=self.workspace and self.workspace not in p.parents: raise ExecutionError("Path escapes workspace.")
        return p
    def run(self,action:dict[str,Any]):
        kind,a=action["type"],action.get("args",{})
        if kind=="read_file":
            p=self.path(a.get("path"))
            if not p.is_file(): raise ExecutionError("File not found.")
            return {"path":str(p),"content":p.read_text(encoding="utf-8")[:self.output_limit]}
        if kind=="write_file":
            p=self.path(a.get("path")); content=a.get("content")
            if not isinstance(content,str): raise ExecutionError("content must be a string.")
            p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding="utf-8")
            return {"path":str(p),"bytes_written":len(content.encode())}
        if kind=="create_directory":
            p=self.path(a.get("path")); p.mkdir(parents=True,exist_ok=True); return {"path":str(p)}
        if kind in {"move_path","delete_path"}:
            p=self.path(a.get("path"))
            if not p.exists(): raise ExecutionError("Path does not exist.")
            if kind=="delete_path": shutil.rmtree(p) if p.is_dir() else p.unlink(); return {"deleted":str(p)}
            dest=self.path(a.get("destination")); dest.parent.mkdir(parents=True,exist_ok=True); shutil.move(str(p),str(dest)); return {"moved":str(p),"destination":str(dest)}
        if kind=="run_command":
            argv=a.get("argv")
            if not isinstance(argv,list) or not argv or not all(isinstance(x,str) for x in argv): raise ExecutionError("Use argv string array. Shell is disabled.")
            cwd=self.path(a.get("cwd",".")); timeout=min(max(int(a.get("timeout",self.timeout)),1),self.timeout)
            env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"HOME":str(self.workspace),"LANG":"en_US.UTF-8","CI":"1"}
            r=subprocess.run(argv,cwd=cwd,env=env,capture_output=True,text=True,timeout=timeout,shell=False,check=False)
            return {"argv":argv,"exit_code":r.returncode,"stdout":r.stdout[-self.output_limit:],"stderr":r.stderr[-self.output_limit:]}
        if kind.startswith("git_"): return self.git(kind,a)
        raise ExecutionError(f"Unsupported action: {kind}")
    def git(self,kind,a):
        m={"git_status":["status","--short","--branch"],"git_diff":["diff","--"],"git_branch_list":["branch","--list"],"git_branch_create":["branch",str(a.get("name",""))],"git_add":["add","--",*a.get("paths",[])],"git_commit":["commit","-m",str(a.get("message",""))]}
        argv=m[kind]
        if kind=="git_branch_create" and not a.get("name"): raise ExecutionError("Branch name required.")
        if kind=="git_commit" and not a.get("message"): raise ExecutionError("Commit message required.")
        r=subprocess.run(["git",*argv],cwd=self.workspace,capture_output=True,text=True,timeout=self.timeout,shell=False,check=False)
        return {"argv":["git",*argv],"exit_code":r.returncode,"stdout":r.stdout[-self.output_limit:],"stderr":r.stderr[-self.output_limit:]}
