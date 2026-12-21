from datetime import UTC, date, datetime, timedelta

import pytest

from app import database, guests


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    database.init_db()


def query(sql, params=()):
    conn = database.get_connection()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return rows


def test_guest_ids_are_unique(db):
    first = guests.create_guest()
    second = guests.create_guest()

    assert first != second
    assert len(query("SELECT id FROM guests")) == 2


def test_seed_creates_five_tasks_for_that_owner_only(db):
    guests.seed_sample_tasks("guest-a", date(2026, 12, 21))

    assert len(query("SELECT id FROM tasks WHERE owner_id = ?", ("guest-a",))) == 5
    assert query("SELECT id FROM tasks WHERE owner_id = ?", ("guest-b",)) == []


def test_seed_covers_categories_and_states(db):
    today = date(2026, 12, 21)
    guests.seed_sample_tasks("guest-a", today)
    rows = query(
        "SELECT due_date, category, done FROM tasks WHERE owner_id = ?", ("guest-a",)
    )

    assert {row["category"] for row in rows} == {"לימודים", "עבודה", "בית"}
    assert any(row["done"] == 1 for row in rows)
    assert any(row["due_date"] is None for row in rows)
    assert any(row["due_date"] == today.isoformat() for row in rows)
    assert any(
        row["done"] == 0 and row["due_date"] and row["due_date"] < today.isoformat()
        for row in rows
    )


def test_expired_guests_are_deleted_with_their_tasks(db):
    now = datetime(2026, 12, 21, 12, 0, tzinfo=UTC)
    old_guest = guests.create_guest(now - timedelta(hours=25))
    new_guest = guests.create_guest(now - timedelta(hours=1))
    guests.seed_sample_tasks(old_guest, now.date())
    guests.seed_sample_tasks(new_guest, now.date())

    guests.delete_expired_guests(now)

    assert [row["id"] for row in query("SELECT id FROM guests")] == [new_guest]
    assert query("SELECT id FROM tasks WHERE owner_id = ?", (old_guest,)) == []
    assert len(query("SELECT id FROM tasks WHERE owner_id = ?", (new_guest,))) == 5