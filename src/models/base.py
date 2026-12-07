"""Базовый класс для всех ORM-моделей."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Общий родитель моделей; хранит metadata со всеми таблицами."""
