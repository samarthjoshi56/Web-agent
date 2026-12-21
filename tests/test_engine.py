from web_agent.engine import Engine
from web_agent.store import Store


def test_execute_and_feedback(tmp_path):
    engine = Engine(tmp_path / "work", Store(tmp_path / "db.sqlite"))
    plan = {"protocol_version": "1.0", "task": {"id": "t", "goal": "write and read"},
            "actions": [{"id": "w", "type": "write_file", "args": {"path": "x", "content": "ok"}},
                        {"id": "r", "type": "read_file", "depends_on": ["w"], "args": {"path": "x"}}]}
    result = engine.submit(plan)
    assert result["status"] == "completed"
    assert result["actions"][1]["result"]["content"] == "ok"


def test_approval(tmp_path):
    engine = Engine(tmp_path / "work", Store(tmp_path / "db.sqlite"))
    (tmp_path / "work" / "x").write_text("x")
    plan = {"protocol_version": "1.0", "task": {"id": "d", "goal": "delete"},
            "actions": [{"id": "d", "type": "delete_path", "args": {"path": "x"}}]}
    first = engine.submit(plan)
    assert first["status"] == "approval_required"
    second = engine.approve(first["actions"][0]["approval_token"])
    assert second["status"] == "succeeded"
