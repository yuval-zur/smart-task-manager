from fastapi import FastAPI, HTTPException

from app.database import get_connection, init_db
from app.models import Task, TaskCreate

app = FastAPI()

init_db()


@app.get("/tasks", response_model=list[Task])
def get_tasks():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, title, due_date, category, done FROM tasks"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/tasks", response_model=Task)
def create_task(task_in: TaskCreate):
    due = task_in.due_date.isoformat() if task_in.due_date else None

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tasks (title, due_date, category) VALUES (?, ?, ?)",
        (task_in.title, due, task_in.category),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return Task(id=new_id, **task_in.model_dump())

@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT id, title, due_date, category, done FROM tasks WHERE id = ?",
        (task_id,),
    ).fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return dict(row)