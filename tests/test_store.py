from web_agent.store import Store


def test_task_updates_preserve_result_and_action_history(tmp_path):
    store = Store(tmp_path / "state.sqlite3")
    store.create_task("task-1", "Build project")
    store.task_status("task-1", "running", {"iteration": 1})
    store.action_status("task-1", "inspect", "succeeded", {"stdout": "ok"})

    store.create_task("task-1", "Build project")
    store.task_status("task-1", "planning")

    task = store.get_task("task-1")
    actions = store.get_actions("task-1")
    assert task["status"] == "planning"
    assert task["result"] == {"iteration": 1}
    assert len(actions) == 1
    assert actions[0]["action_id"] == "inspect"
