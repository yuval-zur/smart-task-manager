import logging
import os
from datetime import date
from pathlib import Path

from fastapi import Cookie, Depends, FastAPI, HTTPException, Request, Response
from fastapi.staticfiles import StaticFiles

from app.ai_parser import parse_task
from app.ai_quota import per_guest_limit, reserve_ai_use
from app.database import get_connection, init_db
from app.guests import (
    GUEST_LIFETIME,
    create_guest,
    delete_expired_guests,
    is_valid_guest,
    seed_sample_tasks,
)
from app.models import Task, TaskCreate, TaskFromText, TaskUpdate
from app.owner import demo_mode, get_owner_id
from app.rate_limit import enforce_rate_limit

logging.basicConfig(level=logging.INFO)

# No CORSMiddleware on purpose: the pages and the API are served from the same
# origin, so browsers allow these requests without it. Adding CORS would only
# let other websites call this API from a visitor's browser.

def limit_api(request: Request) -> None:
    if request.url.path != "/health":
        enforce_rate_limit(request, "api", API_PER_MINUTE, 60)


def limit_ai(request: Request) -> None:
    enforce_rate_limit(request, "ai", AI_PER_MINUTE, 60)

app = FastAPI(dependencies=[Depends(limit_api)])

init_db()
delete_expired_guests()
MAX_TASKS_PER_GUEST = int(os.environ.get("MAX_TASKS_PER_GUEST", "50"))
API_PER_MINUTE = 60
AI_PER_MINUTE = 5
NEW_GUESTS_PER_HOUR = 10

def ensure_below_task_limit(owner_id):
    if not demo_mode():
        return

    conn = get_connection()
    count = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE owner_id = ?", (owner_id,)
    ).fetchone()[0]
    conn.close()

    if count >= MAX_TASKS_PER_GUEST:
        raise HTTPException(
            status_code=409,
            detail=f"Task limit reached ({MAX_TASKS_PER_GUEST}). "
            "Delete a task to add a new one.",
        )

def ensure_ai_quota(owner_id):
    if not demo_mode():
        return

    reason = reserve_ai_use(owner_id)
    if reason == "guest":
        raise HTTPException(
            status_code=429,
            detail=f"You've reached today's limit of {per_guest_limit()} AI uses. You can keep adding tasks with the regular form."
        )
    if reason == "global":
        raise HTTPException(
            status_code=429,
            detail="The demo's daily AI limit has been reached. You can keep adding tasks with the regular form, and try the AI box again tomorrow."
        )

@app.get("/tasks", response_model=list[Task])
def get_tasks(done: bool | None = None, owner_id: str = Depends(get_owner_id)):
    query = "SELECT id, title, due_date, due_time, category, done FROM tasks WHERE owner_id = ?"
    params = [owner_id]

    if done is not None:
        query += " AND done = ?"
        params.append(int(done))

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/tasks", response_model=Task)
def create_task(task_in: TaskCreate, owner_id: str = Depends(get_owner_id)):
    due = task_in.due_date.isoformat() if task_in.due_date else None
    due_time = task_in.due_time.isoformat() if task_in.due_time else None

    ensure_below_task_limit(owner_id)
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tasks (title, due_date, due_time, category, owner_id) VALUES (?, ?, ?, ?, ?)",
        (task_in.title, due, due_time, task_in.category, owner_id),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return Task(id=new_id, **task_in.model_dump())

@app.post("/tasks/from-text", response_model=Task, dependencies=[Depends(limit_ai)])
def create_task_from_text(body: TaskFromText, owner_id: str = Depends(get_owner_id)):
    ensure_below_task_limit(owner_id)
    ensure_ai_quota(owner_id)
    parsed = parse_task(body.text)
    return create_task(TaskCreate(**parsed.model_dump()), owner_id)

@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int, owner_id: str = Depends(get_owner_id)):
    conn = get_connection()
    row = conn.execute(
        "SELECT id, title, due_date, due_time, category, done FROM tasks WHERE id = ? AND owner_id = ?",
        (task_id, owner_id),
    ).fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return dict(row)

@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(
    task_id: int, task_in: TaskUpdate, owner_id: str = Depends(get_owner_id)
):
    fields = task_in.model_dump(exclude_unset=True)

    if not fields:
        raise HTTPException(status_code=400, detail="No fields to update")

    for name in ("title", "category", "done"):
        if name in fields and fields[name] is None:
            raise HTTPException(status_code=422, detail=f"{name} cannot be null")

    if fields.get("due_date") is not None:
        fields["due_date"] = fields["due_date"].isoformat()
    if fields.get("due_time") is not None:
        fields["due_time"] = fields["due_time"].isoformat()
    if "done" in fields:
        fields["done"] = int(fields["done"])

    set_clause = ", ".join(f"{column} = ?" for column in fields)

    conn = get_connection()
    cursor = conn.execute(
        f"UPDATE tasks SET {set_clause} WHERE id = ? AND owner_id = ?",
        (*fields.values(), task_id, owner_id),
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")

    row = conn.execute(
        "SELECT id, title, due_date, due_time, category, done FROM tasks WHERE id = ? AND owner_id = ?",
        (task_id, owner_id),
    ).fetchone()
    conn.close()
    return dict(row)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, owner_id: str = Depends(get_owner_id)):
    conn = get_connection()
    cursor = conn.execute(
        "DELETE FROM tasks WHERE id = ? AND owner_id = ?", (task_id, owner_id)
    )
    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Task not found")

@app.post("/demo/session")
def demo_session(response: Response,request: Request, stm_guest: str | None = Cookie(default=None)):
    if not demo_mode():
        return {"guest": False}

    if stm_guest and is_valid_guest(stm_guest):
        return {"guest": True}

    enforce_rate_limit(request, "guest-create", NEW_GUESTS_PER_HOUR, 3600)

    delete_expired_guests()
    guest_id = create_guest()
    seed_sample_tasks(guest_id, date.today())

    response.set_cookie(
        key="stm_guest",
        value=guest_id,
        max_age=int(GUEST_LIFETIME.total_seconds()),
        httponly=True,
        secure=os.environ.get("COOKIE_SECURE", "true") != "false",
        samesite="lax",
    )
    return {"guest": True}

@app.get("/health")
def health():
    commit = os.environ.get("RENDER_GIT_COMMIT", "local")[:7]
    return {"status": "ok", "version": commit}

STATIC_DIR = Path(__file__).parent / "static"

app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")