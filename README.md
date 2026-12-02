# Tasks API

A small CRUD API for tasks built with **FastAPI**, **PostgreSQL**, **SQLAlchemy 2** and
**Alembic**, packaged with **Docker Compose**.

## Quick start

```bash
docker compose up --build
```

- API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>

| Method | Path          | Description          |
|--------|---------------|----------------------|
| POST   | `/tasks`      | Create a task        |
| GET    | `/tasks`      | List all tasks       |
| GET    | `/tasks/{id}` | Get one task         |
| PATCH  | `/tasks/{id}` | Partially update one |
| DELETE | `/tasks/{id}` | Delete one           |

## Local development (without the API container)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
docker compose up -d --wait db
alembic upgrade head
uvicorn app.main:app --reload
```

## Tests

```bash
pytest tests/unit                                   # no database needed
docker compose --profile test up -d --wait test-db
pytest                                              # unit + integration
docker compose --profile test run --rm --build tests  # everything in Docker
```

## Documentation

- [docs/api.md](docs/api.md) – endpoints, payloads, examples
- [docs/architecture.md](docs/architecture.md) – layers, schema, containers, migrations
- [docs/testing.md](docs/testing.md) – test strategy and how to run it
