"""HTTP-маршруты входа и выхода."""
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.auth import service
from app.auth.dependencies import AuthContext, get_auth_context
from app.auth.schemas import LoginRequest, LoginResponse
from app.database import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)) -> LoginResponse:
    user = service.authenticate(db, payload.username, payload.password)
    token = service.create_session(db, user)
    service.set_session_cookie(response, token)
    return LoginResponse(access_token=token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, context: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)) -> None:
    service.revoke_session(db, context.session)
    service.clear_session_cookie(response)
    response.status_code = status.HTTP_204_NO_CONTENT
