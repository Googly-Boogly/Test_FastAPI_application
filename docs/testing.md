# Testing

```
tests/
├── unit/          # no database – fast, run anywhere
│   ├── conftest.py      FakeCrud + TestClient fixture
│   ├── test_schemas.py  Pydantic validation rules
│   └── test_routes.py   status codes, 404s, PATCH partial updates
└── integration/   # real PostgreSQL
    ├── conftest.py        migrates test DB, per-test rolled-back transaction
    └── test_tasks_api.py  HTTP → FastAPI → PostgreSQL round trips
```

## Unit tests

The router's `crud` module is monkeypatched with `FakeCrud` (an in-memory store) and
`get_db` is overridden, so no database is needed.

```bash
pytest tests/unit
```

## Integration tests

Marked with `@pytest.mark.integration`. They use `TEST_DATABASE_URL`
(default `postgresql+psycopg://tasks:tasks@localhost:5433/tasks_test`).

- The session-scoped `engine` fixture runs `alembic upgrade head` once, so the real
  migrations are exercised.
- Each test gets a session inside an outer transaction (`join_transaction_mode=
  "create_savepoint"`); the app's `commit()` calls only release savepoints and
  everything is rolled back afterwards.

```bash
docker compose --profile test up -d --wait test-db
pytest tests/integration
docker compose --profile test down
```

## Everything

```bash
# on the host (test-db must be running)
pytest --cov=app --cov-report=term-missing

# fully inside Docker
docker compose --profile test run --rm --build tests

# select by marker
pytest -m integration
pytest -m "not integration"
```
