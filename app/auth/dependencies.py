"""Единый механизм авторизации: Bearer или Cookie, приоритет у Authorization."""
from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyCookie, HTTPBearer
from sqlalchemy.orm import Session

from app.auth import service as auth_service
from app.auth.models import AuthSession
from app.database import get_db
from app.users.models import User

bearer_scheme = HTTPBearer(auto_error=False)
cookie_scheme = APIKeyCookie(name=auth_service.COOKIE_NAME, auto_error=False)


@dataclass
class AuthContext:
    user: User
    session: AuthSession


def _unauthorized() -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, "Требуется действующий токен авторизации",
                         headers={"WWW-Authenticate": "Bearer"})


def get_auth_context(request: Request, db: Session = Depends(get_db),
                     _bearer=Depends(bearer_scheme), _cookie: str | None = Depends(cookie_scheme)) -> AuthContext:
    token = None
    authorization = request.headers.get("Authorization")
    if authorization is not None:
        parts = authorization.split()
        if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
            raise _unauthorized()
        token = parts[1]
    elif _cookie:
        token = _cookie
    if not token:
        raise _unauthorized()
    session = auth_service.get_session_by_token(db, token)
    if session is None:
        raise _unauthorized()
    user = db.get(User, session.user_id)
    if user is None:
        raise _unauthorized()
    return AuthContext(user=user, session=session)


def get_current_user(context: AuthContext = Depends(get_auth_context)) -> User:
    return context.user
