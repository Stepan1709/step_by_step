"""Настройки приложения."""

import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://school:school@localhost:5433/school",
)

SECRET_KEY = os.getenv(
    "SECRET_KEY", "dev-only-secret-key-do-not-use-in-production-0123456789"
)
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
