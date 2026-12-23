import asyncio

from web_agent.agent import AgentRunner
from web_agent.engine import Engine
from web_agent.store import Store


def test_agent_runs_plan_execute_feedback_until_done(tmp_path, monkeypatch):
    calls = []

    async def fake_plan(messages):
        calls.append(messages)
        if len(calls) == 1:
            return (
                '{"protocol_version":"1.0","task":{"goal":"create hello"},"actions":['
                '{"id":"create_hello","type":"write_file","args":'
                '{"path":"hello.py","content":"print(\\\"hello\\\")\\n"}}]}'
            )
        return '{"done":true,"summary":"Created hello.py successfully.","evidence":["create_hello"]}'

    monkeypatch.setattr("web_agent.agent.plan", fake_plan)
    store = Store(tmp_path / "state.sqlite3")
    engine = Engine(tmp_path / "workspace", store)
    runner = AgentRunner(engine, store)

    task_id = runner.prepare("Create hello.py")
    asyncio.run(runner.run(task_id))

    assert (tmp_path / "workspace" / "hello.py").read_text() == 'print("hello")\n'
    task = store.get_task(task_id)
    assert task["status"] == "completed"
    assert task["result"]["summary"] == "Created hello.py successfully."
    assert len(calls) == 2
    assert task_id not in runner.runs
