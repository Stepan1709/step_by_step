"""Сервис модулей и уроков: проверки существования и транзакция."""

from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Course, Lesson, Module
from src.repositories.content import ContentRepository
from src.repositories.courses import CourseRepository
from src.schemas.content import LessonCreate, ModuleCreate
from src.services.errors import CourseModuleNotFoundError, CourseNotFoundError


class ContentService:
    """Операции над модулями и уроками курса."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._courses = CourseRepository(session)
        self._content = ContentRepository(session)

    async def get_course_content(self, course_id: int) -> Course:
        """Возвращает курс с модулями и уроками или выбрасывает CourseNotFoundError."""
        course = await self._courses.get_with_content(course_id)
        if course is None:
            raise CourseNotFoundError(course_id)
        return course

    async def add_module(self, course_id: int, data: ModuleCreate) -> Module:
        """Добавляет модуль в конец курса."""
        if await self._courses.get(course_id) is None:
            raise CourseNotFoundError(course_id)
        position = await self._content.next_module_position(course_id)
        module = Module(course_id=course_id, title=data.title, position=position)
        await self._content.add_module(module)
        await self._session.commit()
        return module

    async def add_lesson(self, module_id: int, data: LessonCreate) -> Lesson:
        """Добавляет урок в конец модуля."""
        if await self._content.get_module(module_id) is None:
            raise CourseModuleNotFoundError(module_id)
        position = await self._content.next_lesson_position(module_id)
        lesson = Lesson(
            module_id=module_id,
            title=data.title,
            content=data.content,
            position=position,
        )
        await self._content.add_lesson(lesson)
        await self._session.commit()
        return lesson
