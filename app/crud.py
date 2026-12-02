"""Database operations for tasks."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task
from app.schemas import TaskCreate, TaskUpdate


def create_task(db: Session, data: TaskCreate) -> Task:
    """Insert a new task and return it with its generated fields loaded."""
    task = Task(**data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_tasks(db: Session, skip: int = 0, limit: int = 100) -> list[Task]:
    """Return tasks ordered by id, applying offset/limit paging."""
    query = select(Task).order_by(Task.id).offset(skip).limit(limit)
    return list(db.scalars(query).all())


def get_task(db: Session, task_id: int) -> Task | None:
    """Return the task with the given id, or ``None`` if it does not exist."""
    return db.get(Task, task_id)


def update_task(db: Session, task: Task, data: TaskUpdate) -> Task:
    """Apply only the fields that were sent in ``data`` to ``task``."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    """Delete ``task`` from the database."""
    db.delete(task)
    db.commit()
