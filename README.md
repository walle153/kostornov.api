# Task Manager API — менеджер управления задачами

Учебный проект по учебной практике УП.01.01 (ПМ.01, специальность 09.02.07).
Серверное REST API: FastAPI, SQLAlchemy 2.x, SQLite, Pydantic 2.x.

## Запуск (Windows, Python 3.11+)

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Git Bash: активация — source .venv/Scripts/activate.
Документация: http://127.0.0.1:8000/docs. База taskbox.db создаётся при первом запуске.

## Маршруты

GET /api/health (200); POST /api/users/register (201); POST /api/auth/login (200);
POST /api/auth/logout (204); GET/PATCH /api/users/me (200);
POST /api/tasks (201); GET /api/tasks (200, фильтры status/priority/search/limit/offset);
GET/PATCH/DELETE /api/tasks/{task_id} (200/200/204).

## Авторизация

Серверные сессии: случайный токен 256 бит, в БД только SHA-256 хеш. Токен в JSON и Cookie
access_token (HttpOnly, SameSite=Lax, Path=/, 24 часа). Пароли — PBKDF2-HMAC-SHA256 (аналог
pwdlib[argon2] по ТЗ). Приоритет у заголовка Authorization. Выход отзывает текущую сессию.

## Проверка

Работа API проверяется через Swagger UI (<http://127.0.0.1:8000/docs>) или любой
HTTP-клиент (Postman, curl). Проверяются: регистрация двух пользователей, вход
через Bearer и через Cookie, CRUD задач, фильтрация, поиск и пагинация, запрет
доступа к чужим задачам, отзыв сессии при выходе и сохранность данных после
перезапуска сервера.

## Ограничения

Локальное использование; без защиты от перебора, полноценной CSRF-защиты и ротации токенов.
