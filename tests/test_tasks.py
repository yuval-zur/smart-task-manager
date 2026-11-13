def test_get_tasks_returns_empty_list_on_fresh_db(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_each_test_starts_with_empty_db_first(client):
    client.post("/tasks", json={"title": "task A"})

    assert len(client.get("/tasks").json()) == 1


def test_each_test_starts_with_empty_db_second(client):
    client.post("/tasks", json={"title": "task B"})

    assert len(client.get("/tasks").json()) == 1