"""Ручки для работы с курсами (хранилище в памяти, см. fake_db)."""

from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Path, Query, status

from src.api.dependencies import PaginationDep
from src.fake_db import course_id_counter, courses_db
from src.schemas.courses import CourseCreate, CourseLevel, CourseRead, CourseUpdate

router = APIRouter(
    prefix="/courses",
    tags=["Курсы"],
    responses={404: {"description": "Курс не найден"}},
)

CourseIdPath = Annotated[int, Path(ge=1, description="Идентификатор курса")]


def _get_course_or_404(course_id: int) -> dict[str, Any]:
    """Возвращает курс из хранилища или завершает запрос ответом 404."""
    course = courses_db.get(course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Курс с id={course_id} не найден",
        )
    return course


@router.post(
    "",
    response_model=CourseRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать курс",
)
async def create_course(data: CourseCreate) -> dict[str, Any]:
    """Создаёт курс. Поля `id` и `created_at` заполняет сервер."""
    course_id = next(course_id_counter)
    course = {
        "id": course_id,
        "created_at": datetime.now(UTC),
        **data.model_dump(),
    }
    courses_db[course_id] = course
    return course


@router.get(
    "",
    response_model=list[CourseRead],
    summary="Список курсов",
)
async def list_courses(
    pagination: PaginationDep,
    level: Annotated[
        CourseLevel | None, Query(description="Фильтр по уровню курса")
    ] = None,
) -> list[dict[str, Any]]:
    """Возвращает курсы постранично, при необходимости фильтруя по уровню."""
    courses = list(courses_db.values())
    if level is not None:
        courses = [course for course in courses if course["level"] == level]
    start = pagination.offset
    return courses[start : start + pagination.per_page]


@router.get(
    "/{course_id}",
    response_model=CourseRead,
    summary="Получить курс",
)
async def get_course(course_id: CourseIdPath) -> dict[str, Any]:
    """Возвращает один курс по его id."""
    return _get_course_or_404(course_id)


@router.put(
    "/{course_id}",
    response_model=CourseRead,
    summary="Заменить курс целиком",
)
async def replace_course(course_id: CourseIdPath, data: CourseCreate) -> dict[str, Any]:
    """Полностью заменяет данные курса. Поля `id` и `created_at` сохраняются."""
    existing = _get_course_or_404(course_id)
    course = {
        "id": existing["id"],
        "created_at": existing["created_at"],
        **data.model_dump(),
    }
    courses_db[course_id] = course
    return course


@router.patch(
    "/{course_id}",
    response_model=CourseRead,
    summary="Частично обновить курс",
)
async def update_course(course_id: CourseIdPath, data: CourseUpdate) -> dict[str, Any]:
    """Обновляет только те поля, которые клиент прислал в запросе."""
    course = _get_course_or_404(course_id)
    course.update(data.model_dump(exclude_unset=True))
    return course


@router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить курс",
)
async def delete_course(course_id: CourseIdPath) -> None:
    """Удаляет курс. Повторный вызов вернёт 404, состояние системы то же."""
    _get_course_or_404(course_id)
    del courses_db[course_id]
