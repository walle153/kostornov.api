"""Схемы задач: создание, частичное изменение, ответ, список с пагинацией."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints, model_validator

from app.common import UtcDatetime

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
Description = Annotated[str, StringConstraints(max_length=2000)]
Status = Literal["pending", "in_progress", "completed"]
Priority = Literal["low", "medium", "high"]


class TaskCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Title
    description: Description | None = None
    status: Status = "pending"
    priority: Priority = "medium"
    due_date: date | None = None


class TaskUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Title | None = None
    description: Description | None = None
    status: Status | None = None
    priority: Priority | None = None
    due_date: date | None = None

    @model_validator(mode="after")
    def _validate_patch(self) -> "TaskUpdateRequest":
        if not self.model_fields_set:
            raise ValueError("Запрос должен содержать хотя бы одно изменяемое поле")
        for name in ("title", "status", "priority"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"Поле {name} не может быть null")
        return self


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    title: str
    description: str | None
    status: str
    priority: str
    due_date: date | None
    created_at: UtcDatetime
    updated_at: UtcDatetime


class TaskListResponse(BaseModel):
    items: list[TaskResponse]
    total: int
    limit: int
    offset: int
