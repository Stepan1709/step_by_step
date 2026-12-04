"""Точка входа: создаёт приложение и подключает роутеры."""

from fastapi import FastAPI

from src.api.courses import router as courses_router

app = FastAPI(title="Step by Step School")

app.include_router(courses_router)


@app.get("/health", tags=["Служебные"], summary="Проверка работоспособности")
async def health() -> dict[str, str]:
    """Возвращает 200, если приложение запущено и отвечает."""
    return {"status": "ok"}
