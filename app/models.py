from datetime import date

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    due_date: date | None = None


class Task(TaskCreate):
    id: int
    done: bool = False