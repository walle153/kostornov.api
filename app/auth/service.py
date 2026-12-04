"""Бизнес-логика auth: сессии, токены, Cookie."""
import hashlib
import secrets
from datetime import timedelta

from fastapi import HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import AuthSession
from app.common import utcnow
from app.users import service as users_service
from app.users.models import User

COOKIE_NAME = "access_token"
SESSION_TTL_SECONDS = 24 * 60 * 60
INVALID_CREDENTIALS = "Неверное имя пользователя или пароль"


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def authenticate(db: Session, username: str, password: str) -> User:
    user = users_service.get_by_username(db, username)
    if user is None or not users_service.verify_password(password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, INVALID_CREDENTIALS)
    return user


def create_session(db: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    now = utcnow()
    session = AuthSession(user_id=user.id, token_hash=hash_token(token), created_at=now,
                          expires_at=now + timedelta(seconds=SESSION_TTL_SECONDS))
    db.add(session)
    db.commit()
    return token


def get_session_by_token(db: Session, token: str):
    session = db.execute(select(AuthSession).where(AuthSession.token_hash == hash_token(token))).scalar_one_or_none()
    if session is None:
        return None
    if session.expires_at <= utcnow():
        db.delete(session)
        db.commit()
        return None
    return session


def revoke_session(db: Session, session: AuthSession) -> None:
    db.delete(session)
    db.commit()


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(key=COOKIE_NAME, value=token, max_age=SESSION_TTL_SECONDS,
                        httponly=True, samesite="lax", path="/", secure=False)


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(key=COOKIE_NAME, path="/")
