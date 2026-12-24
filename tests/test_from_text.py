import pytest

from app import ai_parser

SENTENCE = "buy milk tomorrow evening"

GOOD_ANSWER = (
    '{"title": "Buy milk", "due_date": "2026-12-01", '
    '"due_time": "19:00", "category": "בית"}'
)


def use_fake_answer(monkeypatch, answer):
    monkeypatch.setattr(ai_parser, "ask_model", lambda text, today: answer)


def test_from_text_creates_task_from_model_answer(client, monkeypatch):
    use_fake_answer(monkeypatch, GOOD_ANSWER)

    response = client.post("/tasks/from-text", json={"text": SENTENCE})

    assert response.status_code == 200
    task = response.json()
    assert task["title"] == "Buy milk"
    assert task["due_date"] == "2026-12-01"
    assert task["due_time"] == "19:00:00"
    assert task["category"] == "בית"
    assert task["done"] is False

    saved = client.get(f"/tasks/{task['id']}").json()
    assert saved == task


def test_from_text_saves_plain_task_when_model_fails(client, monkeypatch):
    def failing_ask_model(text, today):
        raise RuntimeError("model is down")

    monkeypatch.setattr(ai_parser, "ask_model", failing_ask_model)

    response = client.post("/tasks/from-text", json={"text": SENTENCE})

    assert response.status_code == 200
    task = response.json()
    assert task["title"] == SENTENCE
    assert task["due_date"] is None
    assert task["due_time"] is None
    assert task["category"] == "בית"
    assert len(client.get("/tasks").json()) == 1


def test_from_text_saves_plain_task_on_bad_model_answer(client, monkeypatch):
    use_fake_answer(monkeypatch, "Sorry, I cannot help with that.")

    response = client.post("/tasks/from-text", json={"text": SENTENCE})

    assert response.status_code == 200
    assert response.json()["title"] == SENTENCE


@pytest.mark.parametrize(
    "bad_text",
    ["", "   ", "x" * 501],
    ids=["empty", "only-spaces", "too-long"],
)
def test_from_text_rejects_invalid_text_without_calling_model(
    client, monkeypatch, bad_text
):
    calls = []

    def spy_ask_model(text, today):
        calls.append(text)
        return GOOD_ANSWER

    monkeypatch.setattr(ai_parser, "ask_model", spy_ask_model)

    response = client.post("/tasks/from-text", json={"text": bad_text})

    assert response.status_code == 422
    assert calls == []
    assert client.get("/tasks").json() == []


def test_from_text_accepts_text_of_exactly_200_characters(client, monkeypatch):
    use_fake_answer(monkeypatch, GOOD_ANSWER)

    response = client.post("/tasks/from-text", json={"text": "x" * 200})

    assert response.status_code == 200