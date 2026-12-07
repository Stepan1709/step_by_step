"""Эксперимент: поведение sync и async ручек при одновременных запросах.

Запуск при работающем сервере (в другом терминале):
    python scripts/measure_async.py
"""

import asyncio
import time

import httpx

BASE_URL = "http://127.0.0.1:8000"
PARALLEL_REQUESTS = 5
DEMO_PATHS = [
    "/demo/sync-sleep",
    "/demo/async-sleep",
    "/demo/blocking-in-async",
    "/demo/to-thread",
]


async def measure_batch(client: httpx.AsyncClient, path: str) -> tuple[float, set[int]]:
    """Отправляет пачку одновременных запросов: общее время и набор статусов."""
    started = time.perf_counter()
    responses = await asyncio.gather(
        *(client.get(path) for _ in range(PARALLEL_REQUESTS))
    )
    for response in responses:
        response.raise_for_status()
    elapsed = time.perf_counter() - started
    return elapsed, {response.status_code for response in responses}


async def measure_freeze(client: httpx.AsyncClient) -> float:
    """Измеряет, сколько ждёт /health, пока цикл заблокирован."""
    background = asyncio.create_task(client.get("/demo/blocking-in-async"))
    await asyncio.sleep(0.2)
    started = time.perf_counter()
    await client.get("/health")
    elapsed = time.perf_counter() - started
    await background
    return elapsed


async def main() -> None:
    """Прогоняет все замеры и печатает результаты."""
    async with httpx.AsyncClient(
        base_url=BASE_URL, timeout=30, trust_env=False
    ) as client:
        for path in DEMO_PATHS:
            elapsed, statuses = await measure_batch(client, path)
            print(
                f"{path:<26} {PARALLEL_REQUESTS} запросов: {elapsed:.2f} с, "
                f"статусы: {sorted(statuses)}"
            )
        health_delay = await measure_freeze(client)
        print(f"/health во время блокировки ждал: {health_delay:.2f} с")


if __name__ == "__main__":
    asyncio.run(main())
