"""Заглушка проверяющей системы. В главе 7 заменим запуском кода в Docker."""

import asyncio
import random

TESTS_COUNT = 5
MIN_DURATION_SECONDS = 0.5
MAX_DURATION_SECONDS = 4.0


async def run_tests(code: str) -> int:
    """Имитирует проверку: ждёт случайное время, возвращает число пройденных тестов."""
    await asyncio.sleep(random.uniform(MIN_DURATION_SECONDS, MAX_DURATION_SECONDS))
    return random.randint(0, TESTS_COUNT)
