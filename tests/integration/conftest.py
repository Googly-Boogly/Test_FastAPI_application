"""Fixtures for integration tests against a real PostgreSQL database.

Each test runs inside a transaction that is rolled back afterwards, so tests
are isolated from each other and leave the database empty.
"""

import os
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from app.database import get_db
from app.main import app

DEFAULT_TEST_DATABASE_URL = "postgresql+psycopg://tasks:tasks@localhost:5433/tasks_test"


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """Create an engine for the test database and migrate it to the latest schema."""
    url = os.environ.get("TEST_DATABASE_URL", DEFAULT_TEST_DATABASE_URL)
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", url)
    command.upgrade(alembic_cfg, "head")

    test_engine = create_engine(url)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def db_session(engine: Engine) -> Iterator[Session]:
    """Yield a session whose work is rolled back when the test finishes."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False,
    )
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """Return a test client whose requests share the rolled-back test session."""
    app.dependency_overrides[get_db] = lambda: db_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
