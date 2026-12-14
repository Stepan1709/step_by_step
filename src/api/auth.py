"""Роутер регистрации и входа."""

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from src.api.dependencies import AuthServiceDep
from src.schemas.auth import Token, UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["Авторизация"])


@router.post("/register", status_code=201)
async def register(data: UserCreate, service: AuthServiceDep) -> UserRead:
    """Регистрирует нового пользователя."""
    user = await service.register(data)
    return UserRead.model_validate(user)


@router.post("/login")
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: AuthServiceDep,
) -> Token:
    """Вход по форме OAuth2: поле username содержит email."""
    return await service.login(form.username, form.password)
