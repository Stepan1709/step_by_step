"""ORM-модели проекта. Импорт всех моделей регистрирует их в Base.metadata."""

from src.models.base import Base
from src.models.course import Course
from src.models.lesson import Lesson
from src.models.module import Module
from src.models.user import User

__all__ = ["Base", "Course", "Lesson", "Module", "User"]
