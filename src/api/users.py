"""Роутер данных текущего пользователя."""

from fastapi import APIRouter

from src.api.dependencies import CurrentUserDep
from src.schemas.auth import UserRead

router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.get("/me")
async def read_me(user: CurrentUserDep) -> UserRead:
    """Возвращает профиль владельца токена."""
    return UserRead.model_validate(user)
