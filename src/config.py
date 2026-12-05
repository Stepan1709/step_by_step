"""Настройки приложения."""

import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://school:school@localhost:5433/school",
)
