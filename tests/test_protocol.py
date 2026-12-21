import pytest
from web_agent.protocol import ProtocolError, parse_task


def base():
    return {"protocol_version": "1.0", "task": {"goal": "demo"},
            "actions": [{"id": "a", "type": "create_directory", "args": {"path": "src"}},
                        {"id": "b", "type": "write_file", "depends_on": ["a"],
                         "args": {"path": "src/a", "content": "x"}}]}


def test_valid():
    assert len(parse_task(base())["actions"]) == 2


@pytest.mark.parametrize("change", [
    lambda x: x.update(protocol_version="2"),
    lambda x: x.update(actions=[]),
    lambda x: x["actions"][0].update(type="shell"),
    lambda x: x["actions"][1].update(depends_on=["missing"]),
    lambda x: x["actions"][1].update(depends_on=[{}]),
    lambda x: x["actions"][0].update(args={}),
    lambda x: x["actions"][1].update(args={"path": "x", "content": 5}),
])
def test_invalid(change):
    data = base()
    change(data)
    with pytest.raises(ProtocolError):
        parse_task(data)


def test_cycle():
    data = base()
    data["actions"][0]["depends_on"] = ["b"]
    with pytest.raises(ProtocolError):
        parse_task(data)


def test_invalid_action_type_shape():
    data = base()
    data["actions"][0]["type"] = []
    with pytest.raises(ProtocolError):
        parse_task(data)
