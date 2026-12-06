"""Starts the app for everyday use: no console window, real data folder."""

import logging
import os
import sqlite3
import sys
from pathlib import Path

import uvicorn

from backup_db import make_backup

logger = logging.getLogger(__name__)

DATA_DIR = Path.home() / "SmartTaskManager"
PROJECT_DIR = Path(__file__).resolve().parent


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Without a console (pythonw) sys.stdout and sys.stderr are None.
    # Send them to a log file, so uvicorn can write and we can read errors later.
    with open(DATA_DIR / "server.log", "a", encoding="utf-8", buffering=1) as log_file:
        sys.stdout = log_file
        sys.stderr = log_file

        os.environ.setdefault("TASKS_DB_PATH", str(DATA_DIR / "tasks.db"))
        os.chdir(PROJECT_DIR)

        # A failed backup must never stop the app from starting.
        db_path = Path(os.environ["TASKS_DB_PATH"])
        if db_path.exists():
            try:
                make_backup(db_path, DATA_DIR / "backups")
            except (OSError, sqlite3.Error):
                logger.exception("Backup at startup failed")

        uvicorn.run("app.main:app", host="127.0.0.1", port=8000, use_colors=False)


if __name__ == "__main__":
    main()