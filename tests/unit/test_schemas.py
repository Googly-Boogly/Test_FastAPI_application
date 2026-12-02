"""Unit tests for request/response schemas."""

import pytest
from pydantic import ValidationError

from app.schemas import TITLE_MAX_LENGTH, TaskCreate, TaskUpdate


def test_task_create_applies_defaults() -> None:
    """Only ``title`` is required; the other fields have defaults."""
    task = TaskCreate(title="Buy milk")
    assert task.description is None
    assert task.completed is False


@pytest.mark.parametrize("title", ["", "x" * (TITLE_MAX_LENGTH + 1)])
def test_task_create_rejects_invalid_title(title: str) -> None:
    """Empty and over-long titles are rejected."""
    with pytest.raises(ValidationError):
        TaskCreate(title=title)


def test_task_create_requires_title() -> None:
    """A missing title is rejected."""
    with pytest.raises(ValidationError):
        TaskCreate.model_validate({})


def test_task_update_allows_empty_body() -> None:
    """An empty update is valid and sets no fields."""
    assert TaskUpdate().model_dump(exclude_unset=True) == {}


def test_task_update_tracks_only_sent_fields() -> None:
    """Only explicitly provided fields are reported as set."""
    update = TaskUpdate.model_validate({"completed": True})
    assert update.model_dump(exclude_unset=True) == {"completed": True}


def test_task_update_allows_null_description() -> None:
    """``description`` may be cleared by sending null."""
    update = TaskUpdate.model_validate({"description": None})
    assert update.model_dump(exclude_unset=True) == {"description": None}


@pytest.mark.parametrize("field", ["title", "completed"])
def test_task_update_rejects_null_for_required_columns(field: str) -> None:
    """``title`` and ``completed`` cannot be set to null."""
    with pytest.raises(ValidationError):
        TaskUpdate.model_validate({field: None})
