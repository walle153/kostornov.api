"""HTTP-маршруты модуля users."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.users import service
from app.users.models import User
from app.users.schemas import UserRegisterRequest, UserResponse, UserUpdateRequest

router = APIRouter(prefix="/api/users", tags=["users"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)) -> User:
    return service.register_user(db, payload.username, payload.password)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("/me", response_model=UserResponse)
def update_me(payload: UserUpdateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> User:
    return service.update_username(db, current_user, payload.username)
