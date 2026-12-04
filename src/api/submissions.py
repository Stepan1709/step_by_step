"""Ручки проверки решений."""

import asyncio
import time

from fastapi import APIRouter

from src.schemas.submissions import (
    SubmissionCreate,
    SubmissionResult,
    SubmissionStatus,
)
from src.services.checker import TESTS_COUNT, run_tests

CHECK_TIMEOUT_SECONDS = 3

router = APIRouter(prefix="/submissions", tags=["Решения"])


@router.post("/check", response_model=SubmissionResult, summary="Проверить решение")
async def check_submission(data: SubmissionCreate) -> SubmissionResult:
    """Запускает проверку решения с ограничением по времени."""
    started = time.perf_counter()
    status: SubmissionStatus
    try:
        async with asyncio.timeout(CHECK_TIMEOUT_SECONDS):
            passed_tests = await run_tests(data.code)
    except TimeoutError:
        passed_tests = 0
        status = "timeout"
    else:
        status = "passed" if passed_tests == TESTS_COUNT else "failed"
    return SubmissionResult(
        status=status,
        passed_tests=passed_tests,
        total_tests=TESTS_COUNT,
        duration_seconds=round(time.perf_counter() - started, 2),
    )
