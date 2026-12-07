"""Pydantic-схемы модулей и уроков."""

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.courses import CourseRead

MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 100


class ModuleCreate(BaseModel):
    """Тело запроса для создания модуля; позицию назначает сервер."""

    title: str = Field(min_length=MIN_TITLE_LENGTH, max_length=MAX_TITLE_LENGTH)


class LessonCreate(BaseModel):
    """Тело запроса для создания урока; позицию назначает сервер."""

    title: str = Field(min_length=MIN_TITLE_LENGTH, max_length=MAX_TITLE_LENGTH)
    content: str = Field(min_length=1, description="Текст урока")


class LessonRead(BaseModel):
    """Ответ API: урок."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    module_id: int
    title: str
    content: str
    position: int


class ModuleRead(BaseModel):
    """Ответ API: модуль без уроков."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    course_id: int
    title: str
    position: int


class ModuleWithLessonsRead(ModuleRead):
    """Ответ API: модуль вместе с его уроками."""

    lessons: list[LessonRead]


class CourseContentRead(CourseRead):
    """Ответ API: курс вместе с модулями и уроками."""

    modules: list[ModuleWithLessonsRead]
