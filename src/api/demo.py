"""Демонстрационные ручки главы 2: sync и async, блокировка цикла, gather."""

import asyncio
import time
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, status

from src.api.dependencies import HttpClientDep

router = APIRouter(prefix="/demo", tags=["Демо: async (глава 2)"])

SLEEP_SECONDS = 2
ZEN_URL = "https://httpbin.org/delay/1"


@router.get("/sync-sleep", summary="def и time.sleep")
def sync_sleep() -> dict[str, Any]:
    """Обычная def-ручка: FastAPI выполняет её в пуле потоков."""
    time.sleep(SLEEP_SECONDS)
    return {"mode": "def + time.sleep", "seconds": SLEEP_SECONDS}


@router.get("/async-sleep", summary="async def и asyncio.sleep")
async def async_sleep() -> dict[str, Any]:
    """Асинхронная ручка: во время ожидания цикл обслуживает другие запросы."""
    await asyncio.sleep(SLEEP_SECONDS)
    return {"mode": "async def + asyncio.sleep", "seconds": SLEEP_SECONDS}


@router.get("/blocking-in-async", summary="Блокировка цикла (ошибка)")
async def blocking_in_async() -> dict[str, Any]:
    """НАМЕРЕННАЯ ОШИБКА: time.sleep в async def блокирует весь event loop."""
    time.sleep(SLEEP_SECONDS)
    return {"mode": "async def + time.sleep (так нельзя)", "seconds": SLEEP_SECONDS}


@router.get("/to-thread", summary="Блокирующий вызов через to_thread")
async def to_thread() -> dict[str, Any]:
    """Блокирующая функция уходит в поток, цикл остаётся свободным."""
    await asyncio.to_thread(time.sleep, SLEEP_SECONDS)
    return {"mode": "async def + asyncio.to_thread", "seconds": SLEEP_SECONDS}


async def _fetch_zen(client: httpx.AsyncClient) -> str:
    """Запрашивает случайную фразу у внешнего API."""
    response = await client.get(ZEN_URL)
    response.raise_for_status()
    return response.text


@router.get("/external", summary="Два внешних запроса")
async def external(client: HttpClientDep, parallel: bool = True) -> dict[str, Any]:
    """Делает два запроса к внешнему API: одновременно или по очереди."""
    started = time.perf_counter()
    try:
        if parallel:
            phrases = await asyncio.gather(_fetch_zen(client), _fetch_zen(client))
        else:
            phrases = [await _fetch_zen(client), await _fetch_zen(client)]
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Внешний сервис недоступен",
        ) from exc
    return {
        "phrases": list(phrases),
        "elapsed_seconds": round(time.perf_counter() - started, 2),
    }
