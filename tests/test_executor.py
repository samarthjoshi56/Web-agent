import pytest
from web_agent.executor import Executor, ExecutionError


def test_workspace_and_command(tmp_path):
    executor = Executor(tmp_path)
    executor.run({"type": "write_file", "args": {"path": "x", "content": "hello"}})
    assert executor.run({"type": "read_file", "args": {"path": "x"}})["content"] == "hello"
    result = executor.run({"type": "run_command",
                           "args": {"argv": ["python3", "-c", "print('ok')"]}})
    assert result["exit_code"] == 0
    assert "ok" in result["stdout"]


def test_escape(tmp_path):
    executor = Executor(tmp_path / "work")
    with pytest.raises(ExecutionError):
        executor.path("../outside")


def test_symlink_path_is_rejected(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (workspace / "link").symlink_to(outside, target_is_directory=True)
    executor = Executor(workspace)
    with pytest.raises(ExecutionError):
        executor.path("link/file")


def test_credential_file_read_is_blocked(tmp_path):
    executor = Executor(tmp_path)
    (tmp_path / ".env").write_text("API_KEY=secret")
    with pytest.raises(ExecutionError):
        executor.run({"type": "read_file", "args": {"path": ".env"}})


def test_git_metadata_access_is_blocked(tmp_path):
    executor = Executor(tmp_path)
    with pytest.raises(ExecutionError):
        executor.path(".git/config")


def test_command_output_is_redacted(tmp_path):
    executor = Executor(tmp_path)
    result = executor.run({"type": "run_command",
                           "args": {"argv": ["python3", "-c",
                                             "print('API_KEY=secret-value')"]}})
    assert "secret-value" not in result["stdout"]
    assert "[REDACTED]" in result["stdout"]


def test_oversized_file_write_is_blocked(tmp_path):
    executor = Executor(tmp_path)
    with pytest.raises(ExecutionError, match="exceeds"):
        executor.run({"type": "write_file",
                      "args": {"path": "large.txt", "content": "x" * (5 * 1024 * 1024 + 1)}})


def test_command_output_memory_limit(tmp_path):
    executor = Executor(tmp_path, output_limit=128)
    result = executor.run({"type": "run_command",
                           "args": {"argv": ["python3", "-c", "print('x' * 10000)"]}})
    assert len(result["stdout"].encode()) <= 128


def test_command_timeout(tmp_path):
    executor = Executor(tmp_path, timeout=1)
    result = executor.run({"type": "run_command",
                           "args": {"argv": ["python3", "-c", "import time; time.sleep(3)"]}})
    assert result["timed_out"] is True
    assert result["exit_code"] != 0


def test_command_home_can_be_configured(tmp_path, monkeypatch):
    command_home = tmp_path / "command-home"
    monkeypatch.setenv("WEB_AGENT_COMMAND_HOME", str(command_home))
    executor = Executor(tmp_path / "workspace")
    result = executor.run({
        "type": "run_command",
        "args": {
            "argv": ["python3", "-c", "import os; print(os.environ['HOME'])"]
        },
    })
    assert result["exit_code"] == 0
    assert result["stdout"].strip() == str(command_home)
