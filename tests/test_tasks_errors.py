import pytest


def make_task(client, title="Test task", **extra):
    response = client.post("/tasks", json={"title": title, **extra})
    assert response.status_code == 200
    return response.json()


# ---------- POST /tasks ----------


@pytest.mark.parametrize(
    "bad_body",
    [
        {"title": ""},
        {},
        {"title": "x", "category": "ספורט"},
        {"title": "x", "due_date": "not-a-date"},
        {"title": 123},
    ],
    ids=["empty-title", "missing-title", "unknown-category", "bad-date", "title-not-text"],
)
def test_create_task_rejects_invalid_input(client, bad_body):
    response = client.post("/tasks", json=bad_body)

    assert response.status_code == 422
    assert client.get("/tasks").json() == []


def test_create_task_rejects_broken_json(client):
    response = client.post(
        "/tasks",
        content='{"title": "x" "due_date": "2026-11-07"}',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "evil_title",
    ["'; DROP TABLE tasks; --", "' OR '1'='1"],
    ids=["drop-table", "or-1-equals-1"],
)
def test_sql_injection_text_is_stored_as_plain_title(client, evil_title):
    created = make_task(client, evil_title)
    make_task(client, "normal task")

    tasks = client.get("/tasks").json()

    assert len(tasks) == 2
    assert client.get(f"/tasks/{created['id']}").json()["title"] == evil_title


# ---------- missing tasks ----------


def test_get_missing_task_returns_404(client):
    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_get_task_with_non_numeric_id_returns_422(client):
    response = client.get("/tasks/abc")

    assert response.status_code == 422


def test_patch_missing_task_returns_404(client):
    response = client.patch("/tasks/999", json={"done": True})

    assert response.status_code == 404


def test_delete_missing_task_returns_404(client):
    response = client.delete("/tasks/999")

    assert response.status_code == 404


def test_delete_twice_returns_204_then_404(client):
    created = make_task(client, "delete me twice")

    first = client.delete(f"/tasks/{created['id']}")
    second = client.delete(f"/tasks/{created['id']}")

    assert first.status_code == 204
    assert second.status_code == 404


# ---------- PATCH validation ----------


def test_patch_with_empty_body_returns_400(client):
    created = make_task(client)

    response = client.patch(f"/tasks/{created['id']}", json={})

    assert response.status_code == 400


def test_patch_empty_body_is_checked_before_existence(client):
    response = client.patch("/tasks/999", json={})

    assert response.status_code == 400


@pytest.mark.parametrize(
    "bad_body",
    [
        {"title": ""},
        {"title": None},
        {"category": None},
        {"done": None},
        {"category": "ספורט"},
        {"due_date": "not-a-date"},
    ],
    ids=["empty-title", "null-title", "null-category", "null-done", "unknown-category", "bad-date"],
)
def test_patch_rejects_invalid_values_and_changes_nothing(client, bad_body):
    created = make_task(client, "keep me", category="לימודים")

    response = client.patch(f"/tasks/{created['id']}", json=bad_body)

    assert response.status_code == 422
    assert client.get(f"/tasks/{created['id']}").json() == created


# ---------- filtering ----------


def test_filter_with_invalid_done_value_returns_422(client):
    response = client.get("/tasks?done=maybe")

    assert response.status_code == 422


def test_filter_done_true_with_no_done_tasks_returns_empty_list(client):
    make_task(client, "still open")

    response = client.get("/tasks?done=true")

    assert response.status_code == 200
    assert response.json() == []