import pytest
from fastapi.testclient import TestClient

from app import database, rate_limit
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    database.init_db()
    return TestClient(app)

@pytest.fixture(autouse=True)
def clean_rate_limits():
    rate_limit.reset()