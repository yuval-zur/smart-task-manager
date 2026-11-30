from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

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

class TaskFromText(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=1, max_length=500)