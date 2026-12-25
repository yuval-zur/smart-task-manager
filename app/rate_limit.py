import threading
import time
from collections import deque

from fastapi import HTTPException, Request

from app.owner import demo_mode

_buckets: dict[str, deque[float]] = {}
_lock = threading.Lock()


def hit(key, limit, window_seconds, now=None):
    """Return None if allowed, or the seconds to wait if blocked."""
    now = time.monotonic() if now is None else now
    with _lock:
        bucket = _buckets.setdefault(key, deque())
        while bucket and bucket[0] <= now - window_seconds:
            bucket.popleft()
        if len(bucket) >= limit:
            return int(bucket[0] + window_seconds - now) + 1
        bucket.append(now)
        return None


def reset():
    with _lock:
        _buckets.clear()


def enforce_rate_limit(request: Request, name, limit, window_seconds):
    if not demo_mode():
        return
    ip = request.client.host if request.client else "unknown"
    wait = hit(f"{name}:{ip}", limit, window_seconds)
    if wait is not None:
        when = f"{wait} seconds" if wait < 60 else f"{(wait + 59) // 60} minutes"
        raise HTTPException(
            status_code=429,
            detail=f"Too many requests in a short time. Please try again in {when}.",
            headers={"Retry-After": str(wait)},
        )