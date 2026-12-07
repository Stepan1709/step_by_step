"""Доменные ошибки сервисного слоя."""


class NotFoundError(Exception):
    """Запрошенный объект не найден."""


class CourseNotFoundError(NotFoundError):
    """Курс с указанным id не найден."""

    def __init__(self, course_id: int) -> None:
        super().__init__(f"Курс {course_id} не найден")
        self.course_id = course_id


class CourseModuleNotFoundError(NotFoundError):
    """Модуль с указанным id не найден."""

    def __init__(self, module_id: int) -> None:
        super().__init__(f"Модуль {module_id} не найден")
        self.module_id = module_id
