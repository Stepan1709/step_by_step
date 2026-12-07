"""Эндпоинты курсов: HTTP-слой поверх CourseService."""

from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from src.api.dependencies import CourseServiceDep, PaginationDep
from src.schemas.courses import CourseCreate, CourseLevel, CourseRead, CourseUpdate

router = APIRouter(prefix="/courses", tags=["Курсы"])

CourseIdPath = Annotated[int, Path(ge=1, description="Идентификатор курса")]


@router.post(
    "",
    response_model=CourseRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать курс",
)
async def create_course(data: CourseCreate, service: CourseServiceDep) -> CourseRead:
    """Создаёт курс; id и created_at назначает сервер."""
    course = await service.create(data)
    return CourseRead.model_validate(course)


@router.get("", response_model=list[CourseRead], summary="Список курсов")
async def list_courses(
    pagination: PaginationDep,
    service: CourseServiceDep,
    level: Annotated[
        CourseLevel | None, Query(description="Фильтр по уровню курса")
    ] = None,
) -> list[CourseRead]:
    """Возвращает страницу курсов, при необходимости отфильтрованных по уровню."""
    courses = await service.list_courses(
        level=level, offset=pagination.offset, limit=pagination.per_page
    )
    return [CourseRead.model_validate(course) for course in courses]


@router.get("/{course_id}", response_model=CourseRead, summary="Получить курс")
async def get_course(course_id: CourseIdPath, service: CourseServiceDep) -> CourseRead:
    """Возвращает курс по id или 404."""
    course = await service.get(course_id)
    return CourseRead.model_validate(course)


@router.put("/{course_id}", response_model=CourseRead, summary="Заменить курс")
async def replace_course(
    course_id: CourseIdPath, data: CourseCreate, service: CourseServiceDep
) -> CourseRead:
    """Полностью заменяет поля курса; id и created_at сохраняются."""
    course = await service.replace(course_id, data)
    return CourseRead.model_validate(course)


@router.patch("/{course_id}", response_model=CourseRead, summary="Обновить курс")
async def update_course(
    course_id: CourseIdPath, data: CourseUpdate, service: CourseServiceDep
) -> CourseRead:
    """Обновляет только переданные поля курса."""
    course = await service.update(course_id, data)
    return CourseRead.model_validate(course)


@router.delete(
    "/{course_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить курс"
)
async def delete_course(course_id: CourseIdPath, service: CourseServiceDep) -> None:
    """Удаляет курс; при повторном вызове вернёт 404."""
    await service.delete(course_id)
