from fastapi.testclient import TestClient

from app import database
from app.main import app


def count_guests():
    conn = database.get_connection()
    count = conn.execute("SELECT COUNT(*) FROM guests").fetchone()[0]
    conn.close()
    return count


def test_session_in_local_mode_does_nothing(client, monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)

    response = client.post("/demo/session")

    assert response.json() == {"guest": False}
    assert "set-cookie" not in response.headers
    assert count_guests() == 0


def test_new_visitor_gets_a_guest_with_sample_tasks(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("COOKIE_SECURE", "false")

    response = client.post("/demo/session")

    assert response.json() == {"guest": True}
    assert "stm_guest" in client.cookies
    assert len(client.get("/tasks").json()) == 5


def test_cookie_has_safe_attributes(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.delenv("COOKIE_SECURE", raising=False)

    cookie = client.post("/demo/session").headers["set-cookie"].lower()

    assert "httponly" in cookie
    assert "secure" in cookie
    assert "samesite=lax" in cookie
    assert "max-age=86400" in cookie


def test_returning_visitor_keeps_the_same_guest(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("COOKIE_SECURE", "false")
    client.post("/demo/session")
    first_cookie = client.cookies.get("stm_guest")

    response = client.post("/demo/session")

    assert "set-cookie" not in response.headers
    assert client.cookies.get("stm_guest") == first_cookie
    assert count_guests() == 1


def test_two_visitors_get_separate_guests(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("COOKIE_SECURE", "false")
    other = TestClient(app)

    client.post("/demo/session")
    other.post("/demo/session")
    client.post("/tasks", json={"title": "only mine"})

    assert client.cookies.get("stm_guest") != other.cookies.get("stm_guest")
    other_titles = [task["title"] for task in other.get("/tasks").json()]
    assert "only mine" not in other_titles
    assert count_guests() == 2