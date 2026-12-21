import json,os
from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
from .engine import Engine
from .provider import ProviderNotConfigured,plan
from .store import Store
DATA=Path(os.getenv("WEB_AGENT_DATA_DIR",Path.home()/".web-agent")); WORKSPACE=Path(os.getenv("WEB_AGENT_WORKSPACE",Path.cwd()))
store=Store(DATA/"web-agent.sqlite3"); engine=Engine(WORKSPACE,store); app=FastAPI(title="Web-agent",version="0.1.0")
class TaskRequest(BaseModel):
    plan: str|dict
class ChatRequest(BaseModel):
    message: str
    history: list[dict[str,str]]=Field(default_factory=list)
@app.get("/")
def dashboard(): return FileResponse(Path(__file__).parent/"static"/"index.html")
@app.get("/api/health")
def health(): return {"status":"ok","workspace":str(engine.executor.workspace),"version":"0.1.0"}
@app.get("/api/tasks")
def tasks(): return store.list_tasks()
@app.post("/api/execute")
def execute(req:TaskRequest):
    try: return engine.submit(json.loads(req.plan) if isinstance(req.plan,str) else req.plan)
    except Exception as exc: raise HTTPException(status_code=400,detail=str(exc)) from exc
@app.post("/api/approve/{token}")
def approve(token:str):
    try: return engine.approve(token)
    except KeyError as exc: raise HTTPException(status_code=404,detail=str(exc)) from exc
@app.post("/api/chat")
async def chat(req:ChatRequest):
    try: return {"mode":"provider","plan":await plan([*req.history,{"role":"user","content":req.message}]),"message":"Plan generated. Review it before execution."}
    except ProviderNotConfigured as exc: return {"mode":"handoff","message":str(exc),"prompt":"Ask an AI to return protocol 1.0 JSON actions. Paste the plan in the Action Plan panel. Return execution JSON and errors to the AI for the next iteration."}
    except Exception as exc: raise HTTPException(status_code=502,detail=f"Model provider error: {exc}") from exc
