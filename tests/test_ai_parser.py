from datetime import date, time

import anthropic
import httpx
import pytest

from app import ai_parser

SENTENCE = "buy milk tomorrow evening"
TODAY = date(2026, 11, 30)


def test_parse_task_good_answer(monkeypatch):
    fake_answer = (
        '{"title": "Buy milk", "due_date": "2026-12-01", '
        '"due_time": "19:00", "category": "בית"}'
    )

    def fake_ask_model(text, today):
        return fake_answer

    monkeypatch.setattr(ai_parser, "ask_model", fake_ask_model)

    result = ai_parser.parse_task(
        "buy milk tomorrow evening", today=date(2026, 11, 30)
    )

    assert result.title == "Buy milk"
    assert result.due_date == date(2026, 12, 1)
    assert result.due_time == time(19, 0)
    assert result.category == "בית"

BAD_ANSWERS = [
    pytest.param("Sorry, I cannot help with that.", id="not-json"),
    pytest.param("", id="empty-answer"),
    pytest.param("{}", id="missing-title"),
    pytest.param(
        '{"title": "", "due_date": null, "due_time": null, "category": "בית"}',
        id="empty-title",
    ),
    pytest.param(
        '{"title": "x", "due_date": null, "due_time": null, "category": "ספורט"}',
        id="bad-category",
    ),
    pytest.param(
        '{"title": "x", "due_date": "2026-13-45", "due_time": null, "category": "בית"}',
        id="impossible-date",
    ),
]


def use_fake_answer(monkeypatch, answer):
    monkeypatch.setattr(ai_parser, "ask_model", lambda text, today: answer)


def assert_is_fallback(result):
    assert result.title == SENTENCE
    assert result.due_date is None
    assert result.due_time is None
    assert result.category == "בית"


@pytest.mark.parametrize("answer", BAD_ANSWERS)
def test_parse_task_falls_back_on_bad_answer(monkeypatch, answer):
    use_fake_answer(monkeypatch, answer)

    result = ai_parser.parse_task(SENTENCE, today=TODAY)

    assert_is_fallback(result)


def test_parse_task_falls_back_when_model_times_out(monkeypatch):
    def fake_ask_model(text, today):
        request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
        raise anthropic.APITimeoutError(request=request)

    monkeypatch.setattr(ai_parser, "ask_model", fake_ask_model)

    result = ai_parser.parse_task(SENTENCE, today=TODAY)

    assert_is_fallback(result)


def test_parse_task_accepts_json_wrapped_in_text(monkeypatch):
    answer = (
        "Here is the task:\n```json\n"
        '{"title": "Buy milk", "due_date": "2026-12-01", '
        '"due_time": null, "category": "בית"}\n```'
    )
    use_fake_answer(monkeypatch, answer)

    result = ai_parser.parse_task(SENTENCE, today=TODAY)

    assert result.title == "Buy milk"
    assert result.due_date == date(2026, 12, 1)