"""Unit tests for the ``/tasks`` routes, with the data layer faked out."""

from fastapi.testclient import TestClient

from tests.unit.conftest import FakeCrud


def create(client: TestClient, title: str = "Write tests") -> dict:
    """Create a task through the API and return the response body."""
    response = client.post("/tasks", json={"title": title})
    assert response.status_code == 201
    return response.json()


def test_health(client: TestClient) -> None:
    """The health endpoint reports ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task_returns_201_and_body(client: TestClient) -> None:
    """POST /tasks returns the created task."""
    body = create(client)
    assert body["id"] == 1
    assert body["title"] == "Write tests"
    assert body["completed"] is False
    assert {"created_at", "updated_at", "description"} <= body.keys()


def test_create_task_rejects_invalid_body(client: TestClient, fake_crud: FakeCrud) -> None:
    """Invalid input returns 422 and nothing is stored."""
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422
    assert fake_crud.tasks == {}


def test_list_tasks(client: TestClient) -> None:
    """GET /tasks returns every task in id order."""
    create(client, "a")
    create(client, "b")
    response = client.get("/tasks")
    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["a", "b"]


def test_list_tasks_paging(client: TestClient) -> None:
    """``skip`` and ``limit`` page through the results."""
    for title in "abc":
        create(client, title)
    response = client.get("/tasks", params={"skip": 1, "limit": 1})
    assert [t["title"] for t in response.json()] == ["b"]


def test_list_tasks_rejects_bad_paging(client: TestClient) -> None:
    """Negative ``skip`` or zero ``limit`` returns 422."""
    assert client.get("/tasks", params={"skip": -1}).status_code == 422
    assert client.get("/tasks", params={"limit": 0}).status_code == 422


def test_get_task(client: TestClient) -> None:
    """GET /tasks/{id} returns the matching task."""
    created = create(client)
    response = client.get(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_task_not_found(client: TestClient) -> None:
    """GET on an unknown id returns 404."""
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_update_task_passes_only_sent_fields(client: TestClient, fake_crud: FakeCrud) -> None:
    """PATCH forwards only the fields present in the request body."""
    created = create(client)
    response = client.patch(f"/tasks/{created['id']}", json={"completed": True})
    assert response.status_code == 200
    assert response.json()["completed"] is True
    assert response.json()["title"] == created["title"]
    assert fake_crud.last_update == {"completed": True}


def test_update_task_rejects_null_title(client: TestClient) -> None:
    """PATCH with ``title: null`` returns 422."""
    created = create(client)
    response = client.patch(f"/tasks/{created['id']}", json={"title": None})
    assert response.status_code == 422


def test_update_task_not_found(client: TestClient) -> None:
    """PATCH on an unknown id returns 404."""
    assert client.patch("/tasks/999", json={"completed": True}).status_code == 404


def test_delete_task(client: TestClient, fake_crud: FakeCrud) -> None:
    """DELETE returns 204 with an empty body and removes the task."""
    created = create(client)
    response = client.delete(f"/tasks/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert fake_crud.tasks == {}


def test_delete_task_not_found(client: TestClient) -> None:
    """DELETE on an unknown id returns 404."""
    assert client.delete("/tasks/999").status_code == 404


def test_non_integer_id_returns_422(client: TestClient) -> None:
    """A non-integer path id is rejected by validation."""
    assert client.get("/tasks/abc").status_code == 422
