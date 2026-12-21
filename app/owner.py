import os

from fastapi import Cookie, HTTPException

from app.guests import is_valid_guest


def demo_mode():
    return os.environ.get("DEMO_MODE") == "true"


def get_owner_id(stm_guest: str | None = Cookie(default=None)) -> str:
    if not demo_mode():
        return "local"
    if stm_guest and is_valid_guest(stm_guest):
        return stm_guest
    raise HTTPException(status_code=401, detail="No valid guest session")