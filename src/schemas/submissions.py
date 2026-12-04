"""Схемы проверки решений учеников."""

from typing import Literal

from pydantic import BaseModel, Field

SubmissionStatus = Literal["passed", "failed", "timeout"]


class SubmissionCreate(BaseModel):
    """Тело запроса на проверку решения."""

    task_id: int = Field(ge=1, description="Идентификатор задачи")
    code: str = Field(min_length=1, max_length=10_000, description="Код решения")


class SubmissionResult(BaseModel):
    """Результат проверки решения."""

    status: SubmissionStatus
    passed_tests: int = Field(ge=0)
    total_tests: int = Field(ge=0)
    duration_seconds: float = Field(ge=0)
