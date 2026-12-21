from web_agent.engine import Engine
from web_agent.store import Store
def test_execute_and_feedback(tmp_path):
    e=Engine(tmp_path/"work",Store(tmp_path/"db.sqlite")); p={"protocol_version":"1.0","task":{"id":"t","goal":"write and read"},"actions":[{"id":"w","type":"write_file","args":{"path":"x","content":"ok"}},{"id":"r","type":"read_file","depends_on":["w"],"args":{"path":"x"}}]}
    out=e.submit(p); assert out["status"]=="completed"; assert out["actions"][1]["result"]["content"]=="ok"
def test_approval(tmp_path):
    e=Engine(tmp_path/"work",Store(tmp_path/"db.sqlite")); (tmp_path/"work").mkdir(); (tmp_path/"work"/"x").write_text("x")
    p={"protocol_version":"1.0","task":{"id":"d","goal":"delete"},"actions":[{"id":"d","type":"delete_path","args":{"path":"x"}}]}
    first=e.submit(p); assert first["status"]=="approval_required"; second=e.approve(first["actions"][0]["approval_token"]); assert second["status"]=="succeeded"
