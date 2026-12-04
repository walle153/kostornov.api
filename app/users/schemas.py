"""Публичные схемы модуля users."""
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.common import UtcDatetime

Username = Annotated[str, StringConstraints(min_length=3, max_length=32, pattern=r"^[a-z0-9_]{3,32}$")]
Password = Annotated[str, StringConstraints(min_length=8, max_length=128)]


class UserRegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: Username
    password: Password


class UserUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: Username


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    created_at: UtcDatetime
