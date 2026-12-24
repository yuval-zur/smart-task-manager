from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["לימודים", "עבודה", "בית"]

TITLE_MAX_LENGTH = 200
MIN_DUE_DATE = date(2000, 1, 1)
MAX_DUE_DATE = date(2100, 12, 31)


class TaskBase(BaseModel):
    title: str
    due_date: date | None = None
    due_time: time | None = None
    category: Category = "בית"


class TaskCreate(TaskBase):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=TITLE_MAX_LENGTH)
    due_date: date | None = Field(default=None, ge=MIN_DUE_DATE, le=MAX_DUE_DATE)


class Task(TaskBase):
    id: int
    done: bool = False


class TaskUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=TITLE_MAX_LENGTH)
    due_date: date | None = Field(default=None, ge=MIN_DUE_DATE, le=MAX_DUE_DATE)
    due_time: time | None = None
    category: Category | None = None
    done: bool | None = None


class TaskFromText(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=1, max_length=TITLE_MAX_LENGTH)