"""Точка входа: создаёт приложение и подключает роутеры."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.api import auth, users
from src.api.content import router as content_router
from src.api.courses import router as courses_router
from src.api.demo import router as demo_router
from src.api.submissions import router as submissions_router
from src.db import engine
from src.services.errors import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    NotFoundError,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Создаёт общий HTTP-клиент при старте, закрывает ресурсы при остановке."""
    app.state.http_client = httpx.AsyncClient(timeout=5)
    yield
    await app.state.http_client.aclose()
    await engine.dispose()


app = FastAPI(title="Step by Step School", lifespan=lifespan)

app.include_router(courses_router)
app.include_router(demo_router)
app.include_router(submissions_router)
app.include_router(content_router)
app.include_router(auth.router)
app.include_router(users.router)


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    """Превращает любую доменную ошибку «не найдено» в ответ 404."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.get("/health", tags=["Служебные"], summary="Проверка работоспособности")
async def health() -> dict[str, str]:
    """Возвращает 200, если приложение запущено и отвечает."""
    return {"status": "ok"}


@app.exception_handler(EmailAlreadyRegisteredError)
async def email_exists_handler(
    request: Request, exc: EmailAlreadyRegisteredError
) -> JSONResponse:
    """Занятый email превращается в 409."""
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(InvalidCredentialsError)
async def invalid_credentials_handler(
    request: Request, exc: InvalidCredentialsError
) -> JSONResponse:
    """Неверный логин или пароль превращается в 401."""
    return JSONResponse(
        status_code=401,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )
