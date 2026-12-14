"""Настройки приложения."""

import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://school:school@localhost:5433/school",
)

SECRET_KEY = os.getenv(
    "SECRET_KEY", "f6e49a858a9a364f505b2514c1eab090bcb92a459fb0284e8b48f4264e0095af"
)
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
