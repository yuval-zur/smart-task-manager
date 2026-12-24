import os
import sqlite3
from pathlib import Path


def default_db_path():
    return os.environ.get("TASKS_DB_PATH", "tasks.db")


DB_PATH = default_db_path()


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            due_date TEXT,
            due_time TEXT,
            category TEXT NOT NULL DEFAULT 'בית',
            done INTEGER NOT NULL DEFAULT 0,
            owner_id TEXT NOT NULL DEFAULT 'local'
        )
        """
    )

    columns = [row["name"] for row in conn.execute("PRAGMA table_info(tasks)")]
    if "owner_id" not in columns:
        conn.execute(
            "ALTER TABLE tasks ADD COLUMN owner_id TEXT NOT NULL DEFAULT 'local'"
        )

    conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_owner ON tasks (owner_id)")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS guests (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ai_usage (
            owner_id TEXT NOT NULL,
            day TEXT NOT NULL,
            count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (owner_id, day)
        )
        """
    )
    conn.commit()
    conn.close()