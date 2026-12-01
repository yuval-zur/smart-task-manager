from datetime import date, time

from app import ai_parser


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