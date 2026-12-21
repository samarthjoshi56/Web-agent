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

    def prepare(self, goal):
        task_id = str(uuid.uuid4())
        self.store.create_task(task_id, goal)
        self.runs[task_id] = {
            "goal": goal,
            "messages": [{"role": "user", "content": goal}],
            "step": 0,
            "seen_action_ids": set(),
        }
        return task_id

    def add_approval_result(self, task_id, result):
        run = self.runs.get(task_id)
        if run is not None:
            run["messages"].append({
                "role": "user",
                "content": "Approved action execution result. Continue the same task.\\n"
                           + json.dumps(result),
            })

    async def run(self, task_id):
        state = self.runs.get(task_id)
        if state is None:
            return
        try:
            while state["step"] < self.max_steps:
                self.store.task_status(task_id, "planning")
                raw = await plan(state["messages"])
                response = json.loads(raw)
                if isinstance(response, dict) and response.get("done") is True:
                    summary = response.get("summary", "Task completed.")
                    self.store.task_status(
                        task_id, "completed",
                        {"summary": summary, "iterations": state["step"]},
                    )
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
                self.store.task_status(task_id, "running")
                result = await asyncio.to_thread(self.engine.submit, task)
                state["messages"].append({"role": "assistant", "content": raw})
                state["messages"].append({
                    "role": "user",
                    "content": "Execution result. Continue from this exact state. "
                               "Do not repeat completed side effects.\\n"
                               + json.dumps(result),
                })
                state["step"] += 1
                if result["status"] == "approval_required":
                    self.store.task_status(task_id, "approval_required", result)
                    return

            self.store.task_status(
                task_id, "failed",
                {"error": f"Stopped after {self.max_steps} planning iterations.",
                 "reason": "Iteration limit reached. Review the task before restarting."},
            )
            self.runs.pop(task_id, None)
        except Exception as exc:
            self.store.task_status(
                task_id, "failed",
                {"error": f"{type(exc).__name__}: {exc}"},
            )
            self.runs.pop(task_id, None)
