"""Общие зависимости API, которые переиспользуются в разных ручках."""

from collections.abc import AsyncIterator
from typing import Annotated

import httpx
from fastapi import Depends, HTTPException, Query, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import session_factory
from src.models import User
from src.security import decode_access_token
from src.services.auth import AuthService
from src.services.content import ContentService
from src.services.courses import CourseService


class Pagination:
    """Параметры постраничного вывода из query-строки: ?page=2&per_page=20."""

    def __init__(
        self,
        page: Annotated[int, Query(ge=1, description="Номер страницы")] = 1,
        per_page: Annotated[
            int, Query(ge=1, le=100, description="Элементов на странице")
        ] = 10,
    ):
        self.page = page
        self.per_page = per_page

    @property
    def offset(self) -> int:
        """Сколько элементов пропустить с начала списка."""
        return (self.page - 1) * self.per_page


PaginationDep = Annotated[Pagination, Depends()]


def get_http_client(request: Request) -> httpx.AsyncClient:
    """Возвращает общий HTTP-клиент, созданный в lifespan приложения."""
    return request.app.state.http_client


HttpClientDep = Annotated[httpx.AsyncClient, Depends(get_http_client)]


async def get_session() -> AsyncIterator[AsyncSession]:
    """Выдаёт сессию БД на время одного запроса и закрывает её после ответа."""
    async with session_factory() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_course_service(session: SessionDep) -> CourseService:
    """Собирает сервис курсов поверх сессии текущего запроса."""
    return CourseService(session)


CourseServiceDep = Annotated[CourseService, Depends(get_course_service)]


def get_content_service(session: SessionDep) -> ContentService:
    """Собирает сервис модулей и уроков поверх сессии текущего запроса."""
    return ContentService(session)


ContentServiceDep = Annotated[ContentService, Depends(get_content_service)]


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_auth_service(session: SessionDep) -> AuthService:
    """Создаёт AuthService на сессии текущего запроса."""
    return AuthService(session)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    service: AuthServiceDep,
) -> User:
    """Достаёт пользователя по access-токену или отвечает 401."""
    unauthorized = HTTPException(
        status_code=401,
        detail="Не удалось проверить токен",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token)
    if user_id is None:
        raise unauthorized
    user = await service.get_user(user_id)
    if user is None:
        raise unauthorized
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]
