from fastapi import FastAPI

from app.models import Task, TaskCreate

app = FastAPI()

tasks: list[Task] = []
next_id = 1


@app.get("/tasks")
def get_tasks():
    return tasks


@app.post("/tasks", response_model=Task)
def create_task(task_in: TaskCreate):
    global next_id
    task = Task(id=next_id, **task_in.model_dump())
    next_id += 1
    tasks.append(task)
    return task