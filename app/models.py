from datetime import date, time
from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["לימודים", "עבודה", "בית"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    due_date: date | None = None
    due_time: time | None = None
    category: Category = "בית"

class Task(TaskCreate):
    id: int
    done: bool = False

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1)
    due_date: date | None = None
    due_time: time | None = None
    category: Category | None = None
    done: bool | None = None 