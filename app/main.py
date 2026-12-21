import os
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from app.ai_parser import parse_task
from app.database import get_connection, init_db
from app.models import Task, TaskCreate, TaskFromText, TaskUpdate
from app.owner import get_owner_id

app = FastAPI()

init_db()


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

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tasks (title, due_date, due_time, category, owner_id) VALUES (?, ?, ?, ?, ?)",
        (task_in.title, due, due_time, task_in.category, owner_id),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return Task(id=new_id, **task_in.model_dump())

@app.post("/tasks/from-text", response_model=Task)
def create_task_from_text(body: TaskFromText, owner_id: str = Depends(get_owner_id)):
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

@app.get("/health")
def health():
    commit = os.environ.get("RENDER_GIT_COMMIT", "local")[:7]
    return {"status": "ok", "version": commit}

STATIC_DIR = Path(__file__).parent / "static"

app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")