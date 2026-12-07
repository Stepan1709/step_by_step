# Step by Step School

Учебный бэкенд онлайн-школы с автоматической проверкой кода (мини-Stepik).
Проект строится по главам курса «Backend разработка на Python».

## Стек

Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), asyncpg, Alembic,
PostgreSQL 16 (Docker), httpx, ruff, GitHub Actions.

## Быстрый старт

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

docker compose up -d            # PostgreSQL на порту 5433
alembic upgrade head            # применить миграции
uvicorn src.main:app --reload   # http://localhost:8000/docs
```

Адрес базы можно переопределить переменной окружения `DATABASE_URL`
(по умолчанию `postgresql+asyncpg://school:school@127.0.0.1:5433/school`).

## Структура

- `src/api` — HTTP-слой (роутеры, зависимости)
- `src/services` — бизнес-правила и транзакции
- `src/repositories` — SQL-запросы
- `src/models` — ORM-модели (курсы, модули, уроки)
- `src/schemas` — Pydantic-схемы запросов и ответов
- `migrations` — миграции Alembic
- `scripts` — вспомогательные скрипты (замеры async)

## Проверка кода

```bash
ruff check .
ruff format --check .
```

## Прогресс

- [x] Гл. 1. FastAPI: CRUD, схемы, зависимости
- [x] Гл. 2. Асинхронность: lifespan, httpx, замеры
- [x] Гл. 3. PostgreSQL, SQLAlchemy async, Alembic, слои
- [ ] Гл. 4. Авторизация и роли