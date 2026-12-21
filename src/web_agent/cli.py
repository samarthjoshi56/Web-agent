from pathlib import Path
import typer,uvicorn
from .engine import Engine
from .store import Store
app=typer.Typer(no_args_is_help=True,help="Local-first coding agent runtime.")
def make_engine(workspace): return Engine(workspace,Store(Path.home()/".web-agent"/"state.sqlite3"))
@app.command()
def init(workspace:Path=typer.Argument(Path.cwd())):
    workspace.mkdir(parents=True,exist_ok=True); typer.echo(f"Workspace ready: {workspace.resolve()}")
@app.command()
def run(plan_file:Path,workspace:Path=typer.Option(Path.cwd(),"--workspace","-w")):
    import json
    try:
        result=make_engine(workspace).submit(plan_file.read_text(encoding="utf-8")); typer.echo(json.dumps(result,indent=2))
        if result["status"]!="completed": raise typer.Exit(1)
    except (OSError,ValueError) as exc: typer.echo(str(exc),err=True); raise typer.Exit(2) from exc
@app.command()
def serve(host:str="127.0.0.1",port:int=8765):
    if host not in {"127.0.0.1","localhost"}: typer.echo("Refusing non-local bind.",err=True); raise typer.Exit(2)
    uvicorn.run("web_agent.api:app",host=host,port=port)
