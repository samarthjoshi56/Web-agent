import pytest
from web_agent.executor import Executor,ExecutionError
def test_workspace_and_command(tmp_path):
    e=Executor(tmp_path); e.run({"type":"write_file","args":{"path":"x","content":"hello"}}); assert e.run({"type":"read_file","args":{"path":"x"}})["content"]=="hello"
    assert e.run({"type":"run_command","args":{"argv":["python3","-c","print(1)"]}})["exit_code"]==0
def test_escape(tmp_path):
    e=Executor(tmp_path/"work")
    with pytest.raises(ExecutionError): e.path("../outside")
