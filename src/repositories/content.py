"""Репозиторий модулей и уроков: только SQL-запросы, без commit."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Lesson, Module


class ContentRepository:
    """Доступ к таблицам modules и lessons."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_module(self, module_id: int) -> Module | None:
        """Возвращает модуль по id или None."""
        return await self._session.get(Module, module_id)

    async def next_module_position(self, course_id: int) -> int:
        """Возвращает позицию для нового модуля: максимальная в курсе плюс один."""
        stmt = select(func.coalesce(func.max(Module.position), 0) + 1).where(
            Module.course_id == course_id
        )
        return await self._session.scalar(stmt)

    async def next_lesson_position(self, module_id: int) -> int:
        """Возвращает позицию для нового урока: максимальная в модуле плюс один."""
        stmt = select(func.coalesce(func.max(Lesson.position), 0) + 1).where(
            Lesson.module_id == module_id
        )
        return await self._session.scalar(stmt)

    async def add_module(self, module: Module) -> Module:
        """Добавляет модуль в сессию и получает id от базы."""
        self._session.add(module)
        await self._session.flush()
        return module

    async def add_lesson(self, lesson: Lesson) -> Lesson:
        """Добавляет урок в сессию и получает id от базы."""
        self._session.add(lesson)
        await self._session.flush()
        return lesson
