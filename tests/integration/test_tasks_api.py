"""End-to-end tests: HTTP requests through FastAPI into PostgreSQL."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Task

pytestmark = pytest.mark.integration


def count_tasks(db_session: Session) -> int:
    """Return the number of rows in the ``tasks`` table."""
    return db_session.scalar(select(func.count()).select_from(Task)) or 0


def test_full_crud_lifecycle(client: TestClient) -> None:
    """Create, list, read, update and delete a task, then confirm it is gone."""
    created = client.post("/tasks", json={"title": "Ship it", "description": "v1"})
    assert created.status_code == 201
    task = created.json()
    task_id = task["id"]

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert [t["id"] for t in listed.json()] == [task_id]

    fetched = client.get(f"/tasks/{task_id}")
    assert fetched.status_code == 200
    assert fetched.json() == task

    patched = client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert patched.status_code == 200
    assert patched.json()["completed"] is True
    assert patched.json()["title"] == "Ship it"
    assert patched.json()["description"] == "v1"

    assert client.get(f"/tasks/{task_id}").json()["completed"] is True

    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_create_persists_row_with_database_defaults(
    client: TestClient, db_session: Session
) -> None:
    """A created task is stored with database-generated id and timestamps."""
    body = client.post("/tasks", json={"title": "Persist me"}).json()

    row = db_session.get(Task, body["id"])
    assert row is not None
    assert row.title == "Persist me"
    assert row.completed is False
    assert row.created_at is not None
    assert row.created_at == row.updated_at


def test_patch_changes_updated_at(client: TestClient) -> None:
    """PATCH moves ``updated_at`` forward and leaves ``created_at`` alone."""
    created = client.post("/tasks", json={"title": "Timestamps"}).json()
    patched = client.patch(f"/tasks/{created['id']}", json={"title": "Renamed"}).json()

    assert patched["title"] == "Renamed"
    assert patched["created_at"] == created["created_at"]
    assert patched["updated_at"] > created["updated_at"]


def test_patch_can_clear_description(client: TestClient) -> None:
    """Sending ``description: null`` clears it in the database."""
    created = client.post("/tasks", json={"title": "t", "description": "d"}).json()
    patched = client.patch(f"/tasks/{created['id']}", json={"description": None})
    assert patched.json()["description"] is None


def test_list_is_ordered_and_paged(client: TestClient) -> None:
    """GET /tasks returns rows in id order and respects ``skip``/``limit``."""
    ids = [client.post("/tasks", json={"title": str(i)}).json()["id"] for i in range(3)]

    assert [t["id"] for t in client.get("/tasks").json()] == ids
    paged = client.get("/tasks", params={"skip": 1, "limit": 1}).json()
    assert [t["id"] for t in paged] == [ids[1]]


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_unknown_id_returns_404(client: TestClient, method: str) -> None:
    """Every single-task endpoint returns 404 for an id that is not stored."""
    kwargs = {"json": {"completed": True}} if method == "patch" else {}
    response = client.request(method.upper(), "/tasks/999999", **kwargs)
    assert response.status_code == 404


def test_invalid_input_writes_nothing(client: TestClient, db_session: Session) -> None:
    """Rejected requests leave the database unchanged."""
    assert client.post("/tasks", json={"title": ""}).status_code == 422
    assert client.post("/tasks", json={}).status_code == 422
    assert count_tasks(db_session) == 0
