def make_task(client, title="Test task", **extra):
    response = client.post("/tasks", json={"title": title, **extra})
    assert response.status_code == 200
    return response.json()


def test_get_tasks_returns_empty_list_on_fresh_db(client):
    response = client.get("/tasks")

    assert response.status_code == 201
    assert response.json() == []


def test_each_test_starts_with_empty_db_first(client):
    client.post("/tasks", json={"title": "task A"})

    assert len(client.get("/tasks").json()) == 1


def test_each_test_starts_with_empty_db_second(client):
    client.post("/tasks", json={"title": "task B"})

    assert len(client.get("/tasks").json()) == 1


def test_create_task_with_all_fields(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Submit assignment",
            "due_date": "2026-11-07",
            "category": "לימודים",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Submit assignment"
    assert data["due_date"] == "2026-11-07"
    assert data["category"] == "לימודים"
    assert data["done"] is False


def test_create_task_uses_defaults(client):
    data = make_task(client, "Only a title")

    assert data["due_date"] is None
    assert data["category"] == "בית"
    assert data["done"] is False


def test_list_tasks_returns_all_created_tasks(client):
    make_task(client, "first")
    make_task(client, "second")

    tasks = client.get("/tasks").json()

    assert len(tasks) == 2
    assert {task["title"] for task in tasks} == {"first", "second"}


def test_get_task_by_id(client):
    created = make_task(client, "find me", category="עבודה")

    response = client.get(f"/tasks/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_patch_marks_task_done_and_persists(client):
    created = make_task(client, "finish me")

    response = client.patch(f"/tasks/{created['id']}", json={"done": True})

    assert response.status_code == 200
    assert response.json()["done"] is True
    assert client.get(f"/tasks/{created['id']}").json()["done"] is True


def test_patch_changes_only_the_given_fields(client):
    created = make_task(
        client, "old title", due_date="2026-11-07", category="לימודים"
    )

    response = client.patch(f"/tasks/{created['id']}", json={"title": "new title"})

    data = response.json()
    assert data["title"] == "new title"
    assert data["due_date"] == "2026-11-07"
    assert data["category"] == "לימודים"


def test_patch_can_clear_due_date(client):
    created = make_task(client, "has a date", due_date="2026-11-07")

    response = client.patch(f"/tasks/{created['id']}", json={"due_date": None})

    assert response.status_code == 200
    assert response.json()["due_date"] is None


def test_delete_task_removes_it(client):
    created = make_task(client, "delete me")

    response = client.delete(f"/tasks/{created['id']}")

    assert response.status_code == 204
    assert client.get(f"/tasks/{created['id']}").status_code == 404


def test_filter_tasks_by_done(client):
    make_task(client, "open one")
    make_task(client, "open two")
    finished = make_task(client, "finished")
    client.patch(f"/tasks/{finished['id']}", json={"done": True})

    done_tasks = client.get("/tasks?done=true").json()
    open_tasks = client.get("/tasks?done=false").json()

    assert [task["title"] for task in done_tasks] == ["finished"]
    assert len(open_tasks) == 2