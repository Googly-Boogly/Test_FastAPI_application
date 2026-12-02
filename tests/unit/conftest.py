"""Fixtures for unit tests: the HTTP layer runs against an in-memory fake of ``crud``."""

from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.database import get_db
from app.main import app
from app.models import Task
from app.routers import tasks as tasks_router
from app.schemas import TaskCreate, TaskUpdate


class FakeCrud:
    """In-memory stand-in for ``app.crud`` that records the calls it receives."""

    def __init__(self) -> None:
        """Start with an empty store."""
        self.tasks: dict[int, Task] = {}
        self.next_id = 1
        self.last_update: dict[str, Any] | None = None

    def create_task(self, db: Any, data: TaskCreate) -> Task:
        """Store a new task with generated id and timestamps."""
        now = datetime.now(UTC)
        task = Task(id=self.next_id, created_at=now, updated_at=now, **data.model_dump())
        self.tasks[task.id] = task
        self.next_id += 1
        return task

    def list_tasks(self, db: Any, skip: int = 0, limit: int = 100) -> list[Task]:
        """Return stored tasks ordered by id with paging applied."""
        return sorted(self.tasks.values(), key=lambda t: t.id)[skip : skip + limit]

    def get_task(self, db: Any, task_id: int) -> Task | None:
        """Return a stored task or ``None``."""
        return self.tasks.get(task_id)

    def update_task(self, db: Any, task: Task, data: TaskUpdate) -> Task:
        """Apply the sent fields to ``task`` and remember what was sent."""
        self.last_update = data.model_dump(exclude_unset=True)
        for field, value in self.last_update.items():
            setattr(task, field, value)
        task.updated_at = datetime.now(UTC)
        return task

    def delete_task(self, db: Any, task: Task) -> None:
        """Remove ``task`` from the store."""
        del self.tasks[task.id]


@pytest.fixture
def fake_crud(monkeypatch: pytest.MonkeyPatch) -> FakeCrud:
    """Replace the router's ``crud`` module with a fresh ``FakeCrud``."""
    fake = FakeCrud()
    monkeypatch.setattr(tasks_router, "crud", fake)
    return fake


@pytest.fixture
def client(fake_crud: FakeCrud) -> Iterator[TestClient]:
    """Return a test client whose DB dependency never touches a database."""
    app.dependency_overrides[get_db] = lambda: None
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
