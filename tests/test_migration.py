import sqlite3

from app import database


def test_init_db_migrates_old_database(tmp_path, monkeypatch):
    db_file = tmp_path / "old.db"

    conn = sqlite3.connect(db_file)
    conn.execute(
        """
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            due_date TEXT,
            due_time TEXT,
            category TEXT NOT NULL DEFAULT 'בית',
            done INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.execute("INSERT INTO tasks (title) VALUES ('first')")
    conn.execute("INSERT INTO tasks (title) VALUES ('second')")
    conn.commit()
    conn.close()

    monkeypatch.setattr(database, "DB_PATH", str(db_file))
    database.init_db()
    database.init_db()

    conn = database.get_connection()
    rows = conn.execute("SELECT title, owner_id FROM tasks ORDER BY id").fetchall()
    conn.close()

    assert [(row["title"], row["owner_id"]) for row in rows] == [
        ("first", "local"),
        ("second", "local"),
    ]