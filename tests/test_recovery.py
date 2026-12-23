import asyncio

from web_agent.agent import AgentRunner
from web_agent.engine import Engine
from web_agent.store import Store


def test_agent_recovers_pending_approval_after_restart(tmp_path, monkeypatch):
    calls = []

    async def fake_plan(messages):
        calls.append(messages)
        if len(calls) == 1:
            return (
                '{"protocol_version":"1.0","task":{"goal":"run check"},"actions":['
                '{"id":"run_check","type":"run_command","args":'
                '{"argv":["python3","-c","print(\\\"verified\\\")"]}}]}'
            )
        return '{"done":true,"summary":"Command completed and output was checked.","evidence":["run_check"]}'

    monkeypatch.setattr("web_agent.agent.plan", fake_plan)
    db_path = tmp_path / "state.sqlite3"
    workspace = tmp_path / "workspace"

    store1 = Store(db_path)
    engine1 = Engine(workspace, store1)
    runner1 = AgentRunner(engine1, store1)
    task_id = runner1.prepare("Run a verification command")
    asyncio.run(runner1.run(task_id))

    task = store1.get_task(task_id)
    assert task["status"] == "approval_required"
    assert len(engine1.pending) == 1
    token = next(iter(engine1.pending))

    # Simulate a process restart. Both the run context and approval are loaded from SQLite.
    store2 = Store(db_path)
    engine2 = Engine(workspace, store2)
    runner2 = AgentRunner(engine2, store2)
    assert task_id in runner2.runs
    assert token in engine2.pending

    approved = engine2.approve(token)
    assert approved["status"] == "succeeded"
    runner2.add_approval_result(task_id, approved)
    asyncio.run(runner2.run(task_id))

    final_task = store2.get_task(task_id)
    assert final_task["status"] == "completed"
    assert "Command completed" in final_task["result"]["summary"]
    assert task_id not in runner2.runs
