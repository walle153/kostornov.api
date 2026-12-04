"""HTTP-маршруты модуля tasks."""
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from pydantic import StringConstraints
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.tasks import service
from app.tasks.schemas import Priority, Status, TaskCreateRequest, TaskListResponse, TaskResponse, TaskUpdateRequest
from app.users.models import User

router = APIRouter(prefix="/api/tasks", tags=["tasks"])
SearchQuery = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return service.create_task(db, current_user, payload)


@router.get("", response_model=TaskListResponse)
def list_tasks(status_filter: Status | None = Query(None, alias="status"), priority: Priority | None = Query(None),
               search: SearchQuery | None = Query(None), limit: int = Query(20, ge=1, le=100),
               offset: int = Query(0, ge=0), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> TaskListResponse:
    items, total = service.list_tasks(db, current_user, status_filter=status_filter, priority=priority, search=search, limit=limit, offset=offset)
    return TaskListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int = Path(..., gt=0), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return service.get_owned_task(db, current_user, task_id)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(payload: TaskUpdateRequest, task_id: int = Path(..., gt=0), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = service.get_owned_task(db, current_user, task_id)
    return service.update_task(db, task, payload)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int = Path(..., gt=0), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> None:
    task = service.get_owned_task(db, current_user, task_id)
    service.delete_task(db, task)
