"""Бизнес-логика tasks: CRUD, владелец, фильтры, поиск, пагинация."""
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.common import utcnow
from app.tasks.models import Task
from app.tasks.schemas import TaskCreateRequest, TaskUpdateRequest
from app.users.models import User

TASK_NOT_FOUND = "Задача не найдена"


def create_task(db: Session, user: User, data: TaskCreateRequest) -> Task:
    now = utcnow()
    task = Task(user_id=user.id, title=data.title, description=data.description, status=data.status,
                priority=data.priority, due_date=data.due_date, created_at=now, updated_at=now)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_owned_task(db: Session, user: User, task_id: int) -> Task:
    task = db.execute(select(Task).where(Task.id == task_id, Task.user_id == user.id)).scalar_one_or_none()
    if task is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, TASK_NOT_FOUND)
    return task


def list_tasks(db, user, *, status_filter, priority, search, limit, offset):
    stmt = select(Task).where(Task.user_id == user.id)
    if status_filter is not None:
        stmt = stmt.where(Task.status == status_filter)
    if priority is not None:
        stmt = stmt.where(Task.priority == priority)
    if search is not None:
        stmt = stmt.where(Task.title.contains(search, autoescape=True))
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    rows = db.execute(stmt.order_by(Task.id.desc()).offset(offset).limit(limit)).scalars().all()
    return list(rows), total


def update_task(db: Session, task: Task, data: TaskUpdateRequest) -> Task:
    for field in data.model_fields_set:
        setattr(task, field, getattr(data, field))
    task.updated_at = utcnow()
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()
