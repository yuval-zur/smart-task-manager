import os
from datetime import UTC, datetime

from app.database import get_connection


def per_guest_limit():
    return int(os.environ.get("AI_DAILY_PER_GUEST", "10"))


def global_limit():
    return int(os.environ.get("AI_DAILY_GLOBAL", "200"))


def reserve_ai_use(owner_id, now=None):
    """Count one AI call. Returns None if allowed, or "guest" / "global"."""
    now = now or datetime.now(UTC)
    day = now.date().isoformat()

    conn = get_connection()
    guest_count = conn.execute(
        "SELECT COALESCE(SUM(count), 0) FROM ai_usage WHERE owner_id = ? AND day = ?",
        (owner_id, day),
    ).fetchone()[0]
    total_count = conn.execute(
        "SELECT COALESCE(SUM(count), 0) FROM ai_usage WHERE day = ?", (day,)
    ).fetchone()[0]

    if guest_count >= per_guest_limit():
        conn.close()
        return "guest"
    if total_count >= global_limit():
        conn.close()
        return "global"

    conn.execute(
        "INSERT INTO ai_usage (owner_id, day, count) VALUES (?, ?, 1) "
        "ON CONFLICT(owner_id, day) DO UPDATE SET count = count + 1",
        (owner_id, day),
    )
    conn.commit()
    conn.close()
    return None