import asyncio
import json
import uuid

from .protocol import parse_task
from .provider import plan


class AgentRunner:
    def __init__(self, engine, store, max_steps=20):
        self.engine = engine
        self.store = store
        self.max_steps = max_steps
        self.runs = {}
        for task_id, state in self.store.list_agent_runs():
            task = self.store.get_task(task_id)
            if task and task["status"] not in {"completed", "failed", "cancelled"}:
                self.runs[task_id] = state
                if task["status"] in {"planning", "running", "agent_step_completed", "agent_running", "awaiting_ai"}:
                    self.store.task_status(
                        task_id, "interrupted",
                        {"message": "Process restarted. Review the action history before resuming.",
                         "safe_resume": "Only resume after checking whether the last running command completed."},
                    )

    def prepare(self, goal):
        task_id = str(uuid.uuid4())
        self.store.create_task(task_id, goal)
        state = {
            "goal": goal,
            "messages": [{"role": "user", "content": goal}],
            "step": 0,
            "seen_action_ids": set(),
            "successful_action_ids": [],
        }
        self.runs[task_id] = state
        self.store.save_agent_run(task_id, state)
        return task_id

    def resume(self, task_id):
        task = self.store.get_task(task_id)
        if task is None or task["status"] in {"completed", "failed", "cancelled"}:
            raise ValueError("This task is not resumable.")
        state = self.runs.get(task_id) or self.store.get_agent_run(task_id)
        if state is None:
            raise KeyError("No recoverable autonomous run exists for this task.")
        if task["status"] == "interrupted" and not state.get("recovery_note_added"):
            action_history = self.store.get_actions(task_id)
            state["messages"].append({
                "role": "user",
                "content": "The agent process restarted. Inspect the saved action history and "
                           "previous execution results below. Do not repeat any action that may "
                           "already have completed. If an action is still marked running, its "
                           "outcome is uncertain: inspect the workspace and verify current state "
                           "before planning more changes.\\nSAVED ACTION HISTORY:\\n"
                           + json.dumps(action_history),
            })
            state["recovery_note_added"] = True
        self.runs[task_id] = state
        self.store.save_agent_run(task_id, state)
        return state

    def add_approval_result(self, task_id, result):
        run = self.runs.get(task_id)
        if run is not None:
            run["messages"].append({
                "role": "user",
                "content": "Approved action execution result. Continue the same task.\\n"
                           + json.dumps(result),
            })
            if result.get("status") == "succeeded":
                run.setdefault("successful_action_ids", []).append(result["id"])
            self.store.save_agent_run(task_id, run)

    async def run(self, task_id):
        state = self.runs.get(task_id)
        if state is None:
            return
        try:
            while state["step"] < self.max_steps:
                self.store.save_agent_run(task_id, state)
                self.store.task_status(task_id, "planning")
                raw = await plan(state["messages"])
                response = json.loads(raw)
                if isinstance(response, dict) and response.get("done") is True:
                    evidence = response.get("evidence")
                    successful = set(state.get("successful_action_ids", []))
                    if (not isinstance(evidence, list) or not evidence
                            or not all(isinstance(item, str) for item in evidence)
                            or not set(evidence).issubset(successful)):
                        raise ValueError(
                            "Completion requires evidence that references successful action IDs "
                            "from this task. Inspect and verify the workspace before completing."
                        )
                    summary = response.get("summary", "Task completed.")
                    self.store.task_status(
                        task_id, "completed",
                        {"summary": summary, "iterations": state["step"]},
                    )
                    self.store.delete_agent_run(task_id)
                    self.runs.pop(task_id, None)
                    return

                task = parse_task(response)
                repeated = state["seen_action_ids"].intersection(
                    action["id"] for action in task["actions"]
                )
                if repeated:
                    raise ValueError(
                        "Planner reused action IDs from an earlier iteration: "
                        + ", ".join(sorted(repeated))
                    )
                state["seen_action_ids"].update(action["id"] for action in task["actions"])
                task["task"]["id"] = task_id
                state["messages"].append({"role": "assistant", "content": raw})
                self.store.save_agent_run(task_id, state)
                self.store.task_status(task_id, "running")
                result = await asyncio.to_thread(self.engine.submit, task, None, True)
                self.store.task_status(task_id, "agent_running", result)
                state.setdefault("successful_action_ids", []).extend(
                    item["id"] for item in result["actions"]
                    if item["status"] == "succeeded"
                )
                state["messages"].append({
                    "role": "user",
                    "content": "Execution result. Continue from this exact state. "
                               "Do not repeat completed side effects.\\n"
                               + json.dumps(result),
                })
                state["step"] += 1
                self.store.save_agent_run(task_id, state)
                if result["status"] == "approval_required":
                    self.store.task_status(task_id, "approval_required", result)
                    return

            self.store.task_status(
                task_id, "failed",
                {"error": f"Stopped after {self.max_steps} planning iterations.",
                 "reason": "Iteration limit reached. Review the task before restarting."},
            )
            self.store.delete_agent_run(task_id)
            self.runs.pop(task_id, None)
        except Exception as exc:
            self.store.task_status(
                task_id, "failed",
                {"error": f"{type(exc).__name__}: {exc}"},
            )
            self.store.delete_agent_run(task_id)
            self.runs.pop(task_id, None)
