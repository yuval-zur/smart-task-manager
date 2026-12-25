from datetime import UTC, datetime, timedelta

import pytest

from app import ai_quota, database


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    database.init_db()


def test_default_limits(monkeypatch):
    monkeypatch.delenv("AI_DAILY_PER_GUEST", raising=False)
    monkeypatch.delenv("AI_DAILY_GLOBAL", raising=False)

    assert ai_quota.per_guest_limit() == 10
    assert ai_quota.global_limit() == 200


def test_guest_is_blocked_after_the_personal_limit(db, monkeypatch):
    monkeypatch.setenv("AI_DAILY_PER_GUEST", "3")

    for _ in range(3):
        assert ai_quota.reserve_ai_use("guest-a") is None

    assert ai_quota.reserve_ai_use("guest-a") == "guest"


def test_one_guest_does_not_use_up_another_guests_quota(db, monkeypatch):
    monkeypatch.setenv("AI_DAILY_PER_GUEST", "2")
    ai_quota.reserve_ai_use("guest-a")
    ai_quota.reserve_ai_use("guest-a")

    assert ai_quota.reserve_ai_use("guest-a") == "guest"
    assert ai_quota.reserve_ai_use("guest-b") is None


def test_global_limit_blocks_a_fresh_guest(db, monkeypatch):
    monkeypatch.setenv("AI_DAILY_PER_GUEST", "10")
    monkeypatch.setenv("AI_DAILY_GLOBAL", "3")

    for guest in ("a", "b", "c"):
        assert ai_quota.reserve_ai_use(guest) is None

    assert ai_quota.reserve_ai_use("fresh-guest") == "global"


def test_quota_resets_on_a_new_day(db, monkeypatch):
    monkeypatch.setenv("AI_DAILY_PER_GUEST", "1")
    today = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)

    assert ai_quota.reserve_ai_use("guest-a", today) is None
    assert ai_quota.reserve_ai_use("guest-a", today) == "guest"
    assert ai_quota.reserve_ai_use("guest-a", today + timedelta(days=1)) is None