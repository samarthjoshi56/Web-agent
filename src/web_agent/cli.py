import asyncio
import os
from pathlib import Path
import json
import typer
import uvicorn
from .agent import AgentRunner
from .engine import Engine
from .provider import is_configured
from .store import Store

app = typer.Typer(no_args_is_help=True, help="Local-first coding agent runtime.")


def make_engine(workspace):
    data_dir = Path(os.getenv("WEB_AGENT_DATA_DIR", Path.home() / ".web-agent"))
    return Engine(workspace, Store(data_dir / "web-agent.sqlite3"))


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
                    engine.deny(action["approval_token"])
                    typer.echo("Action not approved.")
                    approval_failed = True
        blocked = any(a["status"] in {"blocked", "failed", "denied"} for a in result["actions"])
        if approval_failed or blocked:
            raise typer.Exit(1)
    except (OSError, ValueError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc


@app.command()
def agent(
    goal: str = typer.Argument(..., help="Coding task to complete."),
    workspace: Path = typer.Option(Path.cwd(), "--workspace", "-w"),
    max_steps: int = typer.Option(20, "--max-steps", min=1, max=100),
):
    """Run an autonomous coding task from the command line."""
    if not is_configured():
        typer.echo(
            "No model API configured. Set WEB_AGENT_MODEL_BASE_URL and WEB_AGENT_MODEL "
            "(and WEB_AGENT_MODEL_API_KEY when required).",
            err=True,
        )
        raise typer.Exit(2)

    engine = make_engine(workspace)
    runner = AgentRunner(engine, engine.store, max_steps=max_steps)
    task_id = runner.prepare(goal)

    async def execute():
        while task_id in runner.runs:
            await runner.run(task_id)
            pending = [
                (token, action) for token, (pending_task, action) in engine.pending.items()
                if pending_task == task_id
            ]
            if not pending:
                break
            for token, action in pending:
                typer.echo("Approval required for this exact terminal or filesystem action:")
                typer.echo(json.dumps(action, indent=2))
                if not typer.confirm("Allow this action?", default=False):
                    engine.deny(token)
                    runner.runs.pop(task_id, None)
                    engine.store.delete_agent_run(task_id)
                    return
                result = await asyncio.to_thread(engine.approve, token)
                runner.add_approval_result(task_id, result)

    try:
        asyncio.run(execute())
    except KeyboardInterrupt:
        engine.store.task_status(task_id, "interrupted", {"error": "Stopped by user."})
        runner.runs.pop(task_id, None)
        typer.echo("Agent interrupted.")
        raise typer.Exit(130)

    typer.echo(json.dumps({
        "task": engine.store.get_task(task_id),
        "actions": engine.store.get_actions(task_id),
    }, indent=2))
    if engine.store.get_task(task_id)["status"] != "completed":
        raise typer.Exit(1)


@app.command()
def resume(
    task_id: str = typer.Argument(..., help="ID of an interrupted or approval-paused task."),
    workspace: Path = typer.Option(Path.cwd(), "--workspace", "-w"),
    max_steps: int = typer.Option(20, "--max-steps", min=1, max=100),
):
    """Resume a saved autonomous task after reviewing its action history."""
    engine = make_engine(workspace)
    runner = AgentRunner(engine, engine.store, max_steps=max_steps)
    try:
        runner.resume(task_id)
    except (KeyError, ValueError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc

    async def execute():
        while task_id in runner.runs:
            pending = [
                (token, action) for token, (pending_task, action) in engine.pending.items()
                if pending_task == task_id
            ]
            if pending:
                for token, action in pending:
                    typer.echo("Approval required for this exact action:")
                    typer.echo(json.dumps(action, indent=2))
                    if not typer.confirm("Allow this action?", default=False):
                        engine.deny(token)
                        runner.runs.pop(task_id, None)
                        engine.store.delete_agent_run(task_id)
                        return
                    result = await asyncio.to_thread(engine.approve, token)
                    runner.add_approval_result(task_id, result)
                continue
            await runner.run(task_id)

    try:
        asyncio.run(execute())
    except KeyboardInterrupt:
        engine.store.task_status(task_id, "interrupted", {"error": "Stopped by user."})
        typer.echo("Agent interrupted.")
        raise typer.Exit(130)
    typer.echo(json.dumps({
        "task": engine.store.get_task(task_id),
        "actions": engine.store.get_actions(task_id),
    }, indent=2))
    if engine.store.get_task(task_id)["status"] != "completed":
        raise typer.Exit(1)


@app.command()
def tasks():
    """List recent tasks recorded by Web-agent."""
    store = Store(Path(os.getenv("WEB_AGENT_DATA_DIR", Path.home() / ".web-agent")) / "web-agent.sqlite3")
    typer.echo(json.dumps(store.list_tasks(), indent=2))


@app.command()
def status(
    task_id: str = typer.Argument(..., help="Task ID to inspect."),
):
    """Show task status and its recorded action history."""
    store = Store(Path(os.getenv("WEB_AGENT_DATA_DIR", Path.home() / ".web-agent")) / "web-agent.sqlite3")
    task = store.get_task(task_id)
    if task is None:
        typer.echo(f"Task not found: {task_id}", err=True)
        raise typer.Exit(2)
    typer.echo(json.dumps({
        "task": task,
        "actions": store.get_actions(task_id),
        "pending_approvals": [
            {"token": token, "action": action}
            for token, pending_task, action in store.list_approvals()
            if pending_task == task_id
        ],
    }, indent=2))


@app.command()
def serve(host: str = "127.0.0.1", port: int = 8765):
    """Start the local dashboard."""
    if host not in {"127.0.0.1", "localhost"}:
        typer.echo("Refusing non-local bind.", err=True)
        raise typer.Exit(2)
    uvicorn.run("web_agent.api:app", host=host, port=port)
