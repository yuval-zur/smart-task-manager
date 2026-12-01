import json
from datetime import date, time
from pathlib import Path

import anthropic
from pydantic import ValidationError

from app.ai_parser import ParsedTask, ask_model, extract_json

EXAMPLES_FILE = Path(__file__).parent / "examples.json"


def to_date(value):
    return date.fromisoformat(value) if value else None


def to_time(value):
    return time.fromisoformat(value) if value else None


def main():
    data = json.loads(EXAMPLES_FILE.read_text(encoding="utf-8"))
    today = date.fromisoformat(data["today"])
    examples = data["examples"]

    date_ok = 0
    time_ok = 0
    category_ok = 0
    all_ok = 0
    errors = 0

    for example in examples:
        text = example["text"]
        expected_date = to_date(example["due_date"])
        expected_time = to_time(example["due_time"])
        expected_category = example["category"]

        try:
            raw = ask_model(text, today)
            result = ParsedTask.model_validate_json(extract_json(raw))
        except (anthropic.APIError, ValidationError) as error:
            errors += 1
            print(f"ERROR  {text}  ({type(error).__name__})")
            continue

        date_match = result.due_date == expected_date
        time_match = result.due_time == expected_time
        category_match = result.category == expected_category

        date_ok += date_match
        time_ok += time_match
        category_ok += category_match

        if date_match and time_match and category_match:
            all_ok += 1
            continue

        print(f"WRONG  {text}")
        if not date_match:
            print(f"       date: expected {expected_date}, got {result.due_date}")
        if not time_match:
            print(f"       time: expected {expected_time}, got {result.due_time}")
        if not category_match:
            print(f"       category: expected {expected_category}, got {result.category}")

    total = len(examples)
    print()
    print(f"Date correct:     {date_ok} of {total}")
    print(f"Time correct:     {time_ok} of {total}")
    print(f"Category correct: {category_ok} of {total}")
    print(f"Everything right: {all_ok} of {total}")
    print(f"Errors (no usable answer): {errors}")


if __name__ == "__main__":
    main()