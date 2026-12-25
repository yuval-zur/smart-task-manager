import json

import pytest
from fastapi.testclient import TestClient

from app import ai_parser
from app.main import app


def model_answer(**overrides):
    answer = {
        "title": "לקנות חלב",
        "due_date": None,
        "due_time": None,
        "category": "בית",
    }
    answer.update(overrides)
    return json.dumps(answer, ensure_ascii=False)


@pytest.fixture
def ai_calls(monkeypatch):
    calls = []

    def fake_ask_model(text, today):
        calls.append(text)
        return model_answer()

    monkeypatch.setattr(ai_parser, "ask_model", fake_ask_model)
    return calls


@pytest.fixture
def demo_mode_on(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("COOKIE_SECURE", "false")


def ask(client, text="לקנות חלב"):
    return client.post("/tasks/from-text", json={"text": text})


def test_guest_is_blocked_after_personal_limit_and_model_is_not_called(
    client, ai_calls, demo_mode_on, monkeypatch
):
    monkeypatch.setenv("AI_DAILY_PER_GUEST", "3")
    client.post("/demo/session")

    for _ in range(3):
        assert ask(client).status_code == 200
    response = ask(client)

    assert response.status_code == 429
    assert "limit" in response.json()["detail"]
    assert len(ai_calls) == 3


def test_global_limit_blocks_a_fresh_guest(
    client, ai_calls, demo_mode_on, monkeypatch
):
    monkeypatch.setenv("AI_DAILY_GLOBAL", "2")
    client.post("/demo/session")
    ask(client)
    ask(client)

    fresh_visitor = TestClient(app)
    fresh_visitor.post("/demo/session")
    response = ask(fresh_visitor)

    assert response.status_code == 429
    assert len(ai_calls) == 2


def test_failed_model_call_still_counts(client, demo_mode_on, monkeypatch):
    monkeypatch.setenv("AI_DAILY_PER_GUEST", "1")
    calls = []

    def failing_ask_model(text, today):
        calls.append(text)
        raise RuntimeError("model is down")

    monkeypatch.setattr(ai_parser, "ask_model", failing_ask_model)
    client.post("/demo/session")

    first = ask(client)
    second = ask(client)

    assert first.status_code == 200
    assert first.json()["title"] == "לקנות חלב"
    assert second.status_code == 429
    assert len(calls) == 1


def test_local_mode_has_no_ai_quota(client, ai_calls, monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.setenv("AI_DAILY_PER_GUEST", "1")

    for _ in range(3):
        assert ask(client).status_code == 200
    assert len(ai_calls) == 3


def test_model_answer_with_absurd_date_falls_back_to_plain_task(client, monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.setattr(
        ai_parser, "ask_model", lambda text, today: model_answer(due_date="2150-01-01")
    )

    response = ask(client, "לקנות חלב מחר")

    assert response.status_code == 200
    assert response.json()["title"] == "לקנות חלב מחר"
    assert response.json()["due_date"] is None