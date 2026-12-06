from app import database


def test_default_db_path_is_tasks_db(monkeypatch):
    monkeypatch.delenv("TASKS_DB_PATH", raising=False)

    assert database.default_db_path() == "tasks.db"


def test_db_path_comes_from_environment_variable(monkeypatch, tmp_path):
    wanted = str(tmp_path / "real" / "tasks.db")
    monkeypatch.setenv("TASKS_DB_PATH", wanted)

    assert database.default_db_path() == wanted


def test_init_db_creates_missing_folder(monkeypatch, tmp_path):
    db_file = tmp_path / "does" / "not" / "exist" / "tasks.db"
    monkeypatch.setattr(database, "DB_PATH", str(db_file))

    database.init_db()

    assert db_file.exists()