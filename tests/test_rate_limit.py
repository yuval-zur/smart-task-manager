import pytest
from fastapi.testclient import TestClient

from app import ai_parser, rate_limit
from app.main import app


@pytest.fixture
def demo_mode_on(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("COOKIE_SECURE", "false")


def test_hit_blocks_after_limit_and_frees_after_window():
    for second in range(3):
        assert rate_limit.hit("k", 3, 60, now=float(second)) is None

    assert rate_limit.hit("k", 3, 60, now=3.0) is not None
    assert rate_limit.hit("other", 3, 60, now=3.0) is None
    assert rate_limit.hit("k", 3, 60, now=61.0) is None


def test_ai_endpoint_allows_five_per_minute_then_returns_429(
    client, demo_mode_on, monkeypatch
):
    calls = []

    def fake_ask_model(text, today):
        calls.append(text)
        return (
            '{"title": "לקנות חלב", "due_date": null,'
            ' "due_time": null, "category": "בית"}'
        )

    monkeypatch.setattr(ai_parser, "ask_model", fake_ask_model)
    client.post("/demo/session")

    for _ in range(5):
        response = client.post("/tasks/from-text", json={"text": "לקנות חלב"})
        assert response.status_code == 200
    response = client.post("/tasks/from-text", json={"text": "לקנות חלב"})

    assert response.status_code == 429
    assert "Retry-After" in response.headers
    assert len(calls) == 5


def test_new_guests_are_limited_but_a_returning_visitor_is_not_counted(
    client, demo_mode_on
):
    for _ in range(15):
        assert client.post("/demo/session").status_code == 200

    for _ in range(9):
        assert TestClient(app).post("/demo/session").status_code == 200
    assert TestClient(app).post("/demo/session").status_code == 429