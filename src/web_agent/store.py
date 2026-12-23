import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Store:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS tasks(
                id TEXT PRIMARY KEY, goal TEXT NOT NULL, status TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP, result_json TEXT
            );
            CREATE TABLE IF NOT EXISTS actions(
                task_id TEXT NOT NULL, action_id TEXT NOT NULL, status TEXT NOT NULL,
                result_json TEXT, PRIMARY KEY(task_id, action_id)
            );
            CREATE TABLE IF NOT EXISTS agent_runs(
                task_id TEXT PRIMARY KEY, state_json TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS pending_approvals(
                token TEXT PRIMARY KEY, task_id TEXT NOT NULL, action_json TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def create_task(self, task_id, goal):
        with self.connect() as db:
            db.execute(
                """INSERT INTO tasks(id,goal,status) VALUES(?,?,?)
                   ON CONFLICT(id) DO UPDATE SET goal=excluded.goal""",
                (task_id, goal, "queued"),
            )

    def task_status(self, task_id, status, result=None):
        with self.connect() as db:
            if result is None:
                db.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
            else:
                db.execute(
                    "UPDATE tasks SET status=?,result_json=? WHERE id=?",
                    (status, json.dumps(result), task_id),
                )

    def action_status(self, task_id, action_id, status, result=None):
        with self.connect() as db:
            db.execute(
                """INSERT INTO actions(task_id,action_id,status,result_json) VALUES(?,?,?,?)
                   ON CONFLICT(task_id,action_id) DO UPDATE SET
                   status=excluded.status,result_json=excluded.result_json""",
                (task_id, action_id, status, json.dumps(result) if result is not None else None),
            )

    def save_agent_run(self, task_id, state):
        serializable = dict(state)
        serializable["seen_action_ids"] = sorted(state.get("seen_action_ids", set()))
        with self.connect() as db:
            db.execute(
                """INSERT INTO agent_runs(task_id,state_json,updated_at) VALUES(?,?,CURRENT_TIMESTAMP)
                   ON CONFLICT(task_id) DO UPDATE SET
                   state_json=excluded.state_json,updated_at=CURRENT_TIMESTAMP""",
                (task_id, json.dumps(serializable)),
            )

    def get_agent_run(self, task_id):
        with self.connect() as db:
            row = db.execute(
                "SELECT state_json FROM agent_runs WHERE task_id=?", (task_id,)
            ).fetchone()
        if row is None:
            return None
        state = json.loads(row["state_json"])
        state["seen_action_ids"] = set(state.get("seen_action_ids", []))
        return state

    def list_agent_runs(self):
        with self.connect() as db:
            rows = db.execute("SELECT task_id,state_json FROM agent_runs").fetchall()
        result = []
        for row in rows:
            state = json.loads(row["state_json"])
            state["seen_action_ids"] = set(state.get("seen_action_ids", []))
            result.append((row["task_id"], state))
        return result

    def delete_agent_run(self, task_id):
        with self.connect() as db:
            db.execute("DELETE FROM agent_runs WHERE task_id=?", (task_id,))

    def save_approval(self, token, task_id, action):
        with self.connect() as db:
            db.execute(
                """INSERT OR REPLACE INTO pending_approvals(token,task_id,action_json)
                   VALUES(?,?,?)""",
                (token, task_id, json.dumps(action)),
            )

    def list_approvals(self):
        with self.connect() as db:
            rows = db.execute(
                "SELECT token,task_id,action_json FROM pending_approvals"
            ).fetchall()
        return [
            (row["token"], row["task_id"], json.loads(row["action_json"]))
            for row in rows
        ]

    def get_approval(self, token):
        with self.connect() as db:
            row = db.execute(
                "SELECT task_id,action_json FROM pending_approvals WHERE token=?", (token,)
            ).fetchone()
        return None if row is None else (row["task_id"], json.loads(row["action_json"]))

    def delete_approval(self, token):
        with self.connect() as db:
            db.execute("DELETE FROM pending_approvals WHERE token=?", (token,))

    def list_tasks(self):
        with self.connect() as db:
            rows = db.execute("SELECT * FROM tasks ORDER BY created_at DESC LIMIT 100").fetchall()
        return [dict(row) for row in rows]

    def get_task(self, task_id):
        with self.connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            return None
        task = dict(row)
        result_json = task.pop("result_json", None)
        task["result"] = json.loads(result_json) if result_json else None
        return task

    def get_actions(self, task_id):
        with self.connect() as db:
            rows = db.execute(
                "SELECT * FROM actions WHERE task_id=? ORDER BY rowid", (task_id,)
            ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            result_json = item.pop("result_json", None)
            item["result"] = json.loads(result_json) if result_json else None
            result.append(item)
        return result
