from pathlib import Path
import json
import typer
import uvicorn
from .engine import Engine
from .store import Store

app = typer.Typer(no_args_is_help=True, help="Local-first coding agent runtime.")


def make_engine(workspace):
    return Engine(workspace, Store(Path.home() / ".web-agent" / "state.sqlite3"))


@app.command()
def init(workspace: Path = typer.Argument(Path.cwd())):
    workspace.mkdir(parents=True, exist_ok=True)
    typer.echo(f"Workspace ready: {workspace.resolve()}")


@app.command()
def run(plan_file: Path, workspace: Path = typer.Option(Path.cwd(), "--workspace", "-w")):
    """Execute a JSON task plan. Risky actions require per-action approval."""
    engine = make_engine(workspace)
    try:
        result = engine.submit(plan_file.read_text(encoding="utf-8"))
        typer.echo(json.dumps(result, indent=2))
        approval_failed = False
        for action in result["actions"]:
            if action["status"] == "approval_required":
                typer.echo("Approval required for this exact action:")
                typer.echo(json.dumps(action["action"], indent=2))
                if typer.confirm("Execute this action?", default=False):
                    approved = engine.approve(action["approval_token"])
                    typer.echo(json.dumps(approved, indent=2))
                    approval_failed |= approved["status"] != "succeeded"
                else:
                    typer.echo("Action not approved.")
                    approval_failed = True
        blocked = any(a["status"] in {"blocked", "failed", "denied"} for a in result["actions"])
        if approval_failed or blocked:
            raise typer.Exit(1)
    except (OSError, ValueError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc


@app.command()
def serve(host: str = "127.0.0.1", port: int = 8765):
    """Start the local dashboard."""
    if host not in {"127.0.0.1", "localhost"}:
        typer.echo("Refusing non-local bind.", err=True)
        raise typer.Exit(2)
    uvicorn.run("web_agent.api:app", host=host, port=port)
