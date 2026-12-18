from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """What the client sends when creating a task."""

    title: str = Field(min_length=5, max_length=200)
    done: bool = False


class Task(TaskCreate):
    """What the API sends back: everything above, plus an id."""

    id: int


class TaskUpdate(BaseModel):
    """What the client sends to change a task. Every field is optional."""

    title: str | None = Field(default=None, min_length=5, max_length=200)
    done: bool | None = None
