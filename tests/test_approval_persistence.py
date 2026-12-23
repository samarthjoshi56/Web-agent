import pytest

from web_agent.engine import Engine
from web_agent.store import Store


def test_pending_approval_survives_engine_restart(tmp_path):
    db_path = tmp_path / "state.sqlite3"
    workspace = tmp_path / "workspace"
    store = Store(db_path)
    engine = Engine(workspace, store)
    task = {
        "protocol_version": "1.0",
        "task": {"goal": "run a harmless command", "id": "persist-approval"},
        "actions": [{
            "id": "version",
            "type": "run_command",
            "args": {"argv": ["python3", "--version"]},
        }],
    }
    result = engine.submit(task)
    assert result["status"] == "approval_required"
    token = result["actions"][0]["approval_token"]

    restarted = Engine(workspace, Store(db_path))
    assert token in restarted.pending
    approved = restarted.approve(token)
    assert approved["status"] == "succeeded"
    with pytest.raises(KeyError):
        restarted.approve(token)


def test_denied_approval_is_not_reusable(tmp_path):
    db_path = tmp_path / "state.sqlite3"
    workspace = tmp_path / "workspace"
    store = Store(db_path)
    engine = Engine(workspace, store)
    task = {
        "protocol_version": "1.0",
        "task": {"goal": "run a command", "id": "approval-once"},
        "actions": [{
            "id": "version",
            "type": "run_command",
            "args": {"argv": ["python3", "--version"]},
        }],
    }
    result = engine.submit(task)
    token = result["actions"][0]["approval_token"]
    engine.pending.pop(token)
    store.delete_approval(token)
    with pytest.raises(KeyError):
        engine.approve(token)
