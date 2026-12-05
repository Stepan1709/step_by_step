"""Сервис курсов: бизнес-правила и управление транзакцией."""

from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Course
from src.repositories.courses import CourseRepository
from src.schemas.courses import CourseCreate, CourseUpdate


class CourseNotFoundError(Exception):
    """Курс с указанным id не найден."""

    def __init__(self, course_id: int) -> None:
        super().__init__(f"Курс {course_id} не найден")
        self.course_id = course_id


class CourseService:
    """Операции над курсами; каждая изменяющая операция завершается commit."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._repo = CourseRepository(session)

    async def get(self, course_id: int) -> Course:
        """Возвращает курс или выбрасывает CourseNotFoundError."""
        course = await self._repo.get(course_id)
        if course is None:
            raise CourseNotFoundError(course_id)
        return course

    async def list_courses(
        self, *, level: str | None, offset: int, limit: int
    ) -> list[Course]:
        """Возвращает страницу курсов."""
        return await self._repo.list_courses(level=level, offset=offset, limit=limit)

    async def create(self, data: CourseCreate) -> Course:
        """Создаёт курс."""
        course = await self._repo.add(Course(**data.model_dump()))
        await self._session.commit()
        return course

    async def replace(self, course_id: int, data: CourseCreate) -> Course:
        """Полностью заменяет поля курса (PUT)."""
        course = await self.get(course_id)
        for field, value in data.model_dump().items():
            setattr(course, field, value)
        await self._session.commit()
        return course

    async def update(self, course_id: int, data: CourseUpdate) -> Course:
        """Обновляет только переданные поля курса (PATCH)."""
        course = await self.get(course_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(course, field, value)
        await self._session.commit()
        return course

    async def delete(self, course_id: int) -> None:
        """Удаляет курс."""
        course = await self.get(course_id)
        await self._repo.delete(course)
        await self._session.commit()
