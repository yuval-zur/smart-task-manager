import secrets
from datetime import UTC, datetime, timedelta

from app.database import get_connection

GUEST_LIFETIME = timedelta(hours=24)


def create_guest(now=None):
    now = now or datetime.now(UTC)
    guest_id = secrets.token_urlsafe(32)

    conn = get_connection()
    conn.execute(
        "INSERT INTO guests (id, created_at) VALUES (?, ?)",
        (guest_id, now.isoformat(timespec="seconds")),
    )
    conn.commit()
    conn.close()
    return guest_id


def seed_sample_tasks(owner_id, today):
    samples = [
        ("להגיש תרגיל בית", today + timedelta(days=2), "לימודים", 0),
        ("להכין מצגת לפגישת צוות", today + timedelta(days=1), "עבודה", 0),
        ("להרשים את המגייס עם מנהל המשימות", today , "עבודה", 1),
        ("לסכם את החומר לבחינה", today - timedelta(days=2), "לימודים", 0),
        ("לקנות מתנה ליום הולדת", None, "בית", 0),
    ]

    conn = get_connection()
    for title, due, category, done in samples:
        conn.execute(
            "INSERT INTO tasks (title, due_date, category, done, owner_id) "
            "VALUES (?, ?, ?, ?, ?)",
            (title, due.isoformat() if due else None, category, done, owner_id),
        )
    conn.commit()
    conn.close()


def delete_expired_guests(now=None):
    now = now or datetime.now(UTC)
    cutoff = (now - GUEST_LIFETIME).isoformat(timespec="seconds")

    conn = get_connection()
    conn.execute(
        "DELETE FROM tasks WHERE owner_id IN "
        "(SELECT id FROM guests WHERE created_at < ?)",
        (cutoff,),
    )
    conn.execute("DELETE FROM guests WHERE created_at < ?", (cutoff,))
    conn.commit()
    conn.close()

def is_valid_guest(guest_id, now=None):
    now = now or datetime.now(UTC)
    cutoff = (now - GUEST_LIFETIME).isoformat(timespec="seconds")

    conn = get_connection()
    row = conn.execute(
        "SELECT 1 FROM guests WHERE id = ? AND created_at >= ?",
        (guest_id, cutoff),
    ).fetchone()
    conn.close()
    return row is not None