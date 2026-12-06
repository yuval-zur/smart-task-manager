import sqlite3

import pytest

import backup_db


def make_db(path, titles):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY, title TEXT)")
    conn.executemany("INSERT INTO tasks (title) VALUES (?)", [(t,) for t in titles])
    conn.commit()
    conn.close()


def read_titles(path):
    conn = sqlite3.connect(path)
    rows = conn.execute("SELECT title FROM tasks ORDER BY id").fetchall()
    conn.close()
    return [row[0] for row in rows]


def test_backup_can_be_opened_and_has_all_the_tasks(tmp_path):
    db = tmp_path / "tasks.db"
    make_db(db, ["buy milk", "לשלם חשבון חשמל"])

    backup = backup_db.make_backup(db, tmp_path / "backups")

    assert backup.exists()
    assert read_titles(backup) == ["buy milk", "לשלם חשבון חשמל"]


def test_backup_does_not_change_the_original(tmp_path):
    db = tmp_path / "tasks.db"
    make_db(db, ["one", "two"])

    backup_db.make_backup(db, tmp_path / "backups")

    assert read_titles(db) == ["one", "two"]


def test_missing_database_is_an_error_and_creates_nothing(tmp_path):
    missing = tmp_path / "nope.db"

    with pytest.raises(FileNotFoundError):
        backup_db.make_backup(missing, tmp_path / "backups")

    assert not missing.exists()


def test_only_the_newest_backups_are_kept(tmp_path):
    db = tmp_path / "tasks.db"
    make_db(db, ["x"])
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    for day in range(1, 6):
        (backup_dir / f"tasks_2000-01-0{day}_10-00-00.db").write_text("old")

    backup_db.make_backup(db, backup_dir, keep=3)

    names = sorted(path.name for path in backup_dir.glob("tasks_*.db"))
    assert len(names) == 3
    assert "tasks_2000-01-01_10-00-00.db" not in names
    assert "tasks_2000-01-02_10-00-00.db" not in names