"""Pydantic schemas for request validation and response serialisation."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

TITLE_MAX_LENGTH = 200


class TaskCreate(BaseModel):
    """Request body for creating a task."""

    title: str = Field(min_length=1, max_length=TITLE_MAX_LENGTH)
    description: str | None = None
    completed: bool = False


class TaskUpdate(BaseModel):
    """Request body for partially updating a task; every field is optional."""

    title: str | None = Field(default=None, min_length=1, max_length=TITLE_MAX_LENGTH)
    description: str | None = None
    completed: bool | None = None

    @field_validator("title", "completed")
    @classmethod
    def reject_explicit_null(cls, value: Any) -> Any:
        """Reject ``null`` for fields that are required in the database."""
        if value is None:
            raise ValueError("may be omitted but must not be null")
        return value


class TaskRead(BaseModel):
    """Response body describing a stored task."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    completed: bool
    created_at: datetime
    updated_at: datetime
