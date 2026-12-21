from datetime import UTC, datetime, timedelta

from app import guests


def as_guest(client, guest_id):
    client.cookies.clear()
    client.cookies.set("stm_guest", guest_id)


def test_local_mode_ignores_cookies(client, monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    assert client.get("/tasks").status_code == 200


def test_demo_mode_without_cookie_is_rejected(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    assert client.get("/tasks").status_code == 401


def test_demo_mode_with_unknown_cookie_is_rejected(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    as_guest(client, "made-up-id")
    assert client.get("/tasks").status_code == 401


def test_demo_mode_with_expired_guest_is_rejected(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    old_guest = guests.create_guest(datetime.now(UTC) - timedelta(hours=25))
    as_guest(client, old_guest)
    assert client.get("/tasks").status_code == 401


def test_guests_only_see_their_own_tasks(client, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    guest_a = guests.create_guest()
    guest_b = guests.create_guest()
    guests.seed_sample_tasks(guest_a, datetime.now(UTC).date())
    guests.seed_sample_tasks(guest_b, datetime.now(UTC).date())

    as_guest(client, guest_a)
    assert len(client.get("/tasks").json()) == 5
    client.post("/tasks", json={"title": "only for A"})

    as_guest(client, guest_b)
    titles = [task["title"] for task in client.get("/tasks").json()]
    assert len(titles) == 5
    assert "only for A" not in titles