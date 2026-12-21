import uuid
from .executor import Executor
from .policy import APPROVAL,DENY,approval_token,classify
from .protocol import parse_task

class Engine:
    def __init__(self,workspace,store):
        self.executor=Executor(workspace); self.store=store; self.pending={}
    def submit(self,raw,approvals=None):
        task=parse_task(raw); task_id=task.get("task",{}).get("id") or str(uuid.uuid4())
        self.store.create_task(task_id,task["task"]["goal"]); approvals=approvals or set()
        completed={}; results=[]
        for action in task["actions"]:
            aid=action["id"]
            if any(dep not in completed or completed[dep]["status"]!="succeeded" for dep in action.get("depends_on",[])):
                item={"id":aid,"status":"blocked","error":"A dependency did not succeed."}
            else:
                category,reason=classify(action); token=approval_token(action)
                if category==DENY: item={"id":aid,"status":"denied","error":reason}
                elif category==APPROVAL and token not in approvals:
                    item={"id":aid,"status":"approval_required","reason":reason,"approval_token":token,"action":action}
                    self.pending[token]=action
                else:
                    try:
                        output=self.executor.run(action); status="succeeded" if output.get("exit_code",0)==0 else "failed"
                        item={"id":aid,"status":status,"result":output}
                        if status=="failed": item["error"]=output.get("stderr") or "Command returned non-zero exit code."
                    except Exception as exc: item={"id":aid,"status":"failed","error":f"{type(exc).__name__}: {exc}"}
            completed[aid]=item; results.append(item); self.store.action_status(task_id,aid,item["status"],item)
        status="approval_required" if any(x["status"]=="approval_required" for x in results) else ("failed" if any(x["status"] not in {"succeeded"} for x in results) else "completed")
        response={"protocol_version":"1.0","task_id":task_id,"goal":task["task"]["goal"],"status":status,"actions":results,"feedback":"Return this complete result to the AI planner. Continue from failed or blocked actions. Do not repeat completed side effects."}
        self.store.task_status(task_id,status,response); return response
    def approve(self,token):
        action=self.pending.pop(token,None)
        if action is None: raise KeyError("Approval token is invalid or already used.")
        return self.execute_approved(action,token)
    def execute_approved(self,action,token):
        try:
            output=self.executor.run(action); status="succeeded" if output.get("exit_code",0)==0 else "failed"
            return {"action_id":action["id"],"status":status,"result":output}
        except Exception as exc: return {"action_id":action["id"],"status":"failed","error":str(exc)}
