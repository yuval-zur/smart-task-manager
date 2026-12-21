import pytest

from app.main import app
from app.owner import get_owner_id


@pytest.fixture
def as_owner():
    def switch(owner_id):
        app.dependency_overrides[get_owner_id] = lambda: owner_id

    yield switch
    app.dependency_overrides.clear()


def create_task_as(as_owner, client, owner, title):
    as_owner(owner)
    response = client.post("/tasks", json={"title": title})
    assert response.status_code == 200
    return response.json()["id"]


def test_list_shows_only_own_tasks(client, as_owner):
    create_task_as(as_owner, client, "alice", "alice task")
    create_task_as(as_owner, client, "bob", "bob task")

    as_owner("alice")
    titles = [task["title"] for task in client.get("/tasks").json()]
    assert titles == ["alice task"]

    as_owner("bob")
    titles = [task["title"] for task in client.get("/tasks").json()]
    assert titles == ["bob task"]


def test_cannot_read_another_owners_task(client, as_owner):
    task_id = create_task_as(as_owner, client, "alice", "alice task")

    as_owner("bob")
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_cannot_update_another_owners_task(client, as_owner):
    task_id = create_task_as(as_owner, client, "alice", "alice task")

    as_owner("bob")
    response = client.patch(f"/tasks/{task_id}", json={"done": True})
    assert response.status_code == 404

    as_owner("alice")
    assert client.get(f"/tasks/{task_id}").json()["done"] is False


def test_cannot_delete_another_owners_task(client, as_owner):
    task_id = create_task_as(as_owner, client, "alice", "alice task")

    as_owner("bob")
    assert client.delete(f"/tasks/{task_id}").status_code == 404

    as_owner("alice")
    assert client.get(f"/tasks/{task_id}").status_code == 200


def test_response_does_not_expose_owner_id(client, as_owner):
    as_owner("alice")
    response = client.post("/tasks", json={"title": "alice task"})
    assert "owner_id" not in response.json()