import threading
import uuid

from .executor import Executor
from .policy import APPROVAL, DENY, approval_token, classify
from .protocol import parse_task


class Engine:
    def __init__(self, workspace, store):
        self.executor = Executor(workspace)
        self.store = store
        self.pending = {
            token: (task_id, action)
            for token, task_id, action in self.store.list_approvals()
        }
        self.run_lock = threading.Lock()

    def submit(self, raw, approvals=None, agent_mode=False):
        with self.run_lock:
            return self._submit_locked(raw, approvals, agent_mode)

    def _submit_locked(self, raw, approvals=None, agent_mode=False):
        task = parse_task(raw)
        task_id = task.get("task", {}).get("id") or str(uuid.uuid4())
        self.store.create_task(task_id, task["task"]["goal"])
        self.store.task_status(task_id, "running")
        approvals = approvals or set()
        completed, results = {}, []
        for action in task["actions"]:
            aid = action["id"]
            self.store.action_status(task_id, aid, "running", {"type": action["type"]})
            if any(dep not in completed or completed[dep]["status"] != "succeeded"
                   for dep in action.get("depends_on", [])):
                item = {"id": aid, "status": "blocked",
                        "error": "A dependency did not succeed. Return this result to the planner."}
            else:
                category, reason = classify(action)
                if action["type"] == "write_file":
                    try:
                        if self.executor.path(action["args"].get("path")).exists():
                            category, reason = APPROVAL, "The target file already exists and will be overwritten."
                    except Exception:
                        pass
                token = approval_token(action, task_id)
                if category == DENY:
                    item = {"id": aid, "status": "denied", "error": reason}
                elif category == APPROVAL and token not in approvals:
                    item = {"id": aid, "status": "approval_required", "reason": reason,
                            "approval_token": token, "action": action}
                    self.pending[token] = (task_id, action)
                    self.store.save_approval(token, task_id, action)
                else:
                    item = self._execute(action)
            completed[aid] = item
            results.append(item)
            self.store.action_status(task_id, aid, item["status"], item)
        status = ("approval_required" if any(x["status"] == "approval_required" for x in results)
                  else "failed" if any(x["status"] != "succeeded" for x in results)
                  else "completed")
        response = {"protocol_version": "1.0", "task_id": task_id,
                    "goal": task["task"]["goal"], "status": status, "actions": results,
                    "feedback": "Return this result to the AI planner. Continue from failed, blocked, or approved actions. Never repeat completed side effects."}
        persisted_status = "agent_step_completed" if agent_mode and status == "completed" else status
        self.store.task_status(task_id, persisted_status, response)
        return response

    def _execute(self, action):
        try:
            output = self.executor.run(action)
            status = "succeeded" if output.get("exit_code", 0) == 0 and not output.get("timed_out") else "failed"
            item = {"id": action["id"], "status": status, "result": output}
            if status == "failed":
                item["error"] = ("Command timed out." if output.get("timed_out")
                                 else output.get("stderr") or "Command returned non-zero exit code.")
            return item
        except Exception as exc:
            return {"id": action["id"], "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}"}

    def deny(self, token):
        with self.run_lock:
            pending = self.pending.pop(token, None) or self.store.get_approval(token)
            if pending is None:
                raise KeyError("Approval token is invalid or already used.")
            task_id, action = pending
            self.store.delete_approval(token)
            result = {
                "id": action["id"],
                "status": "denied",
                "error": "User denied this exact action.",
            }
            self.store.action_status(task_id, action["id"], "denied", result)
            self.store.task_status(task_id, "failed", result)
            return {"task_id": task_id, **result}

    def approve(self, token):
        with self.run_lock:
            pending = self.pending.get(token) or self.store.get_approval(token)
            if pending is None:
                raise KeyError("Approval token is invalid or already used.")
            task_id, action = pending
            # Consume the approval before execution so a process crash cannot replay it.
            self.pending.pop(token, None)
            self.store.delete_approval(token)
            self.store.action_status(
                task_id, action["id"], "running", {"type": action["type"], "approved": True}
            )
            result = self._execute(action)
            self.store.action_status(task_id, action["id"], result["status"], result)
            self.store.task_status(task_id, "awaiting_ai", result)
            return {"task_id": task_id, **result,
                    "feedback": "Send this approved action result to the AI planner. Continue with dependent actions only after checking this result."}
