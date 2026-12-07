"""Pydantic-схемы курсов: входные (создание, обновление) и выходные (чтение)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

CourseLevel = Literal["beginner", "intermediate", "advanced"]

MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 1000


def _clean_title(value: str) -> str:
    """Обрезает пробелы по краям и проверяет минимальную длину названия."""
    cleaned = value.strip()
    if len(cleaned) < MIN_TITLE_LENGTH:
        raise ValueError(
            f"Название должно содержать минимум {MIN_TITLE_LENGTH} символа "
            "без учёта пробелов по краям"
        )
    return cleaned


class CourseBase(BaseModel):
    """Поля, общие для создания курса и для его чтения."""

    title: str = Field(
        min_length=MIN_TITLE_LENGTH,
        max_length=MAX_TITLE_LENGTH,
        description="Название курса",
    )
    description: str | None = Field(
        default=None,
        max_length=MAX_DESCRIPTION_LENGTH,
        description="Описание курса",
    )
    price: int = Field(ge=0, description="Цена в рублях, 0 для бесплатного курса")
    level: CourseLevel = "beginner"


class CourseCreate(CourseBase):
    """Тело запроса для создания курса (POST) и полной замены (PUT)."""

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        return _clean_title(value)


class CourseUpdate(BaseModel):
    """Тело запроса для частичного обновления (PATCH): все поля необязательные."""

    title: str | None = Field(
        default=None,
        min_length=MIN_TITLE_LENGTH,
        max_length=MAX_TITLE_LENGTH,
    )
    description: str | None = Field(default=None, max_length=MAX_DESCRIPTION_LENGTH)
    price: int | None = Field(default=None, ge=0)
    level: CourseLevel | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str | None) -> str:
        # Отсутствие поля допустимо, а явный null для названия нет.
        if value is None:
            raise ValueError("Название нельзя заменить на null")
        return _clean_title(value)

    @field_validator("price", "level")
    @classmethod
    def forbid_null(cls, value: int | str | None) -> int | str:
        if value is None:
            raise ValueError("Это поле нельзя заменить на null")
        return value


class CourseRead(CourseBase):
    """Ответ API: данные курса вместе с полями, которые заполняет сервер."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
