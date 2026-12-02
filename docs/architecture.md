# Architecture

## Layers

```
HTTP request
   │
   ▼
app/routers/tasks.py   – routes, status codes, 404 handling
   │  validates with
   ├──────────────► app/schemas.py   – Pydantic: TaskCreate / TaskUpdate / TaskRead
   │  calls
   ▼
app/crud.py            – plain functions that read/write via a SQLAlchemy Session
   │
   ▼
app/models.py          – SQLAlchemy `Task` model  ──►  PostgreSQL `tasks` table
```

Supporting modules:

- `app/config.py` – `Settings` (pydantic-settings) read from env vars / `.env`.
- `app/database.py` – engine, `SessionLocal`, and the `get_db()` dependency
  (one session per request).
- `app/main.py` – builds the `FastAPI` app, includes the router, exposes `/health`.

Routes depend only on `get_db` and the `crud` module, which is what makes them easy to
test: unit tests swap `crud` for an in-memory fake, integration tests swap `get_db` for
a session bound to a rolled-back transaction.

## Database schema

Managed by Alembic (`alembic/versions/`). The API container runs
`alembic upgrade head` before starting Uvicorn.

| Column        | Type           | Constraints                   |
|---------------|----------------|-------------------------------|
| `id`          | `INTEGER`      | primary key, auto-increment   |
| `title`       | `VARCHAR(200)` | not null                      |
| `description` | `TEXT`         | nullable                      |
| `completed`   | `BOOLEAN`      | not null, default `false`     |
| `created_at`  | `TIMESTAMPTZ`  | not null, default `now()`     |
| `updated_at`  | `TIMESTAMPTZ`  | not null, default `now()`, set on update |

### Adding a migration

```bash
# edit app/models.py, then (with the dev database running):
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Containers (`docker-compose.yml`)

| Service   | Profile | Purpose                                         | Host port |
|-----------|---------|-------------------------------------------------|-----------|
| `db`      | default | Development PostgreSQL 17 (named volume)        | 5432      |
| `api`     | default | The FastAPI app (`runtime` Dockerfile stage)    | 8000      |
| `test-db` | `test`  | Throw-away PostgreSQL for tests (tmpfs storage) | 5433      |
| `tests`   | `test`  | Runs `pytest` (`test` Dockerfile stage)         | –         |

## Design choices

- **Sync SQLAlchemy** – simpler code and tests; FastAPI runs sync endpoints in a
  thread pool, which is plenty for this workload.
- **Integer ids** – simple and human-friendly; swap to UUIDs if ids must be unguessable.
- **Alembic over `create_all`** – schema changes are versioned and repeatable.
