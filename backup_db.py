"""Makes a safe copy of the tasks database.

Run it from the project folder:  python backup_db.py
"""

import os
import sqlite3
from datetime import datetime
from pathlib import Path

# Same folder as in run_app.py
DATA_DIR = Path.home() / "SmartTaskManager"
KEEP_LAST = 30


def make_backup(db_path, backup_dir, keep=KEEP_LAST):
    db_path = Path(db_path)
    backup_dir = Path(backup_dir)

    # sqlite3.connect creates an empty file if it is missing,
    # so check first, or we would "back up" an empty database.
    if not db_path.exists():
        raise FileNotFoundError(f"No database found at {db_path}")

    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    target = backup_dir / f"tasks_{stamp}.db"

    source = sqlite3.connect(db_path)
    destination = sqlite3.connect(target)
    try:
        source.backup(destination)
    finally:
        destination.close()
        source.close()

    # Names start with the date, so sorting by name is sorting by age.
    for old in sorted(backup_dir.glob("tasks_*.db"))[:-keep]:
        old.unlink()

    return target


def main():
    db_path = os.environ.get("TASKS_DB_PATH", str(DATA_DIR / "tasks.db"))
    target = make_backup(db_path, DATA_DIR / "backups")
    print(f"Backup saved: {target}")


if __name__ == "__main__":
    main()