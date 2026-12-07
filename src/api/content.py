"""Эндпоинты структуры курса: модули и уроки."""

from typing import Annotated

from fastapi import APIRouter, Path, status

from src.api.dependencies import ContentServiceDep
from src.schemas.content import (
    CourseContentRead,
    LessonCreate,
    LessonRead,
    ModuleCreate,
    ModuleRead,
)

router = APIRouter(tags=["Модули и уроки"])

CourseIdPath = Annotated[int, Path(ge=1, description="Идентификатор курса")]
ModuleIdPath = Annotated[int, Path(ge=1, description="Идентификатор модуля")]


@router.get(
    "/courses/{course_id}/content",
    response_model=CourseContentRead,
    summary="Курс с модулями и уроками",
)
async def get_course_content(
    course_id: CourseIdPath, service: ContentServiceDep
) -> CourseContentRead:
    """Возвращает курс вместе с модулями и уроками или 404."""
    course = await service.get_course_content(course_id)
    return CourseContentRead.model_validate(course)


@router.post(
    "/courses/{course_id}/modules",
    response_model=ModuleRead,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить модуль в курс",
)
async def add_module(
    course_id: CourseIdPath, data: ModuleCreate, service: ContentServiceDep
) -> ModuleRead:
    """Добавляет модуль в конец курса; позицию назначает сервер."""
    module = await service.add_module(course_id, data)
    return ModuleRead.model_validate(module)


@router.post(
    "/modules/{module_id}/lessons",
    response_model=LessonRead,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить урок в модуль",
)
async def add_lesson(
    module_id: ModuleIdPath, data: LessonCreate, service: ContentServiceDep
) -> LessonRead:
    """Добавляет урок в конец модуля; позицию назначает сервер."""
    lesson = await service.add_lesson(module_id, data)
    return LessonRead.model_validate(lesson)
