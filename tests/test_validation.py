import pytest

from app import main


def test_title_is_trimmed(client):
    response = client.post("/tasks", json={"title": "  hello  "})
    assert response.status_code == 200
    assert response.json()["title"] == "hello"


def test_whitespace_only_title_is_rejected(client):
    assert client.post("/tasks", json={"title": "   "}).status_code == 422


def test_title_length_limit(client):
    assert client.post("/tasks", json={"title": "a" * 200}).status_code == 200
    assert client.post("/tasks", json={"title": "a" * 201}).status_code == 422


def test_update_title_rules(client):
    task_id = client.post("/tasks", json={"title": "x"}).json()["id"]
    assert client.patch(f"/tasks/{task_id}", json={"title": "   "}).status_code == 422
    assert (
        client.patch(f"/tasks/{task_id}", json={"title": "a" * 201}).status_code == 422
    )


@pytest.mark.parametrize("bad_date", ["1999-12-31", "2101-01-01"])
def test_due_date_outside_range_is_rejected(client, bad_date):
    response = client.post("/tasks", json={"title": "x", "due_date": bad_date})
    assert response.status_code == 422


@pytest.mark.parametrize("good_date", ["2000-01-01", "2100-12-31"])
def test_due_date_at_range_edges_is_accepted(client, good_date):
    response = client.post("/tasks", json={"title": "x", "due_date": good_date})
    assert response.status_code == 200


def test_free_text_length_limit(client):
    assert client.post("/tasks/from-text", json={"text": "a" * 201}).status_code == 422


def test_guest_cannot_exceed_task_limit(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("COOKIE_SECURE", "false")
    monkeypatch.setattr(main, "MAX_TASKS_PER_GUEST", 6)
    client.post("/demo/session")

    assert client.post("/tasks", json={"title": "sixth"}).status_code == 200
    response = client.post("/tasks", json={"title": "seventh"})

    assert response.status_code == 409
    assert "limit" in response.json()["detail"].lower()


def test_local_mode_has_no_task_limit(client, monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.setattr(main, "MAX_TASKS_PER_GUEST", 2)

    for number in range(4):
        response = client.post("/tasks", json={"title": f"task {number}"})
        assert response.status_code == 200