"""Репозиторий курсов: только SQL-запросы, без бизнес-правил и commit."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models import Course, Module


class CourseRepository:
    """Доступ к таблице courses."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, course_id: int) -> Course | None:
        """Возвращает курс по id или None, если его нет."""
        return await self._session.get(Course, course_id)

    async def list_courses(
        self, *, level: str | None, offset: int, limit: int
    ) -> list[Course]:
        """Возвращает страницу курсов, при необходимости с фильтром по уровню."""
        stmt = select(Course).order_by(Course.id).offset(offset).limit(limit)
        if level is not None:
            stmt = stmt.where(Course.level == level)
        result = await self._session.scalars(stmt)
        return list(result.all())

    async def add(self, course: Course) -> Course:
        """Добавляет курс в сессию и сразу получает id и created_at от базы."""
        self._session.add(course)
        await self._session.flush()
        return course

    async def delete(self, course: Course) -> None:
        """Помечает курс на удаление (выполнится при commit)."""
        await self._session.delete(course)

    async def get_with_content(self, course_id: int) -> Course | None:
        """Возвращает курс сразу с модулями и уроками (без ленивой загрузки)."""
        stmt = (
            select(Course)
            .where(Course.id == course_id)
            .options(selectinload(Course.modules).selectinload(Module.lessons))
        )
        return await self._session.scalar(stmt)
