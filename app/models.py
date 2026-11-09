from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["לימודים", "עבודה", "בית"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    due_date: date | None = None
    category: Category = "בית"


class Task(TaskCreate):
    id: int
    done: bool = False