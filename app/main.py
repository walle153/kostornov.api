"""Точка входа: экземпляр FastAPI, маршрутизаторы, инициализация БД."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.auth.router import router as auth_router
from app.database import init_db
from app.tasks.router import router as tasks_router
from app.users.router import router as users_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Task Manager API", version="1.0.0",
              description="Менеджер управления задачами: регистрация, авторизация по сессиям (Bearer и Cookie), CRUD персональных задач.",
              lifespan=lifespan)
app.include_router(users_router)
app.include_router(auth_router)
app.include_router(tasks_router)


@app.get("/api/health", tags=["service"])
def health() -> dict:
    return {"status": "ok"}
