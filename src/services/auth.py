"""Бизнес-логика регистрации и входа."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import User
from src.repositories.users import UserRepository
from src.schemas.auth import Token, UserCreate
from src.security import (
    DUMMY_HASH,
    create_access_token,
    hash_password,
    verify_password,
)
from src.services.errors import EmailAlreadyRegisteredError, InvalidCredentialsError


class AuthService:
    """Регистрация, проверка пароля и выдача токена."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def register(self, data: UserCreate) -> User:
        """Создаёт пользователя; email приводится к нижнему регистру."""
        email = data.email.lower()
        if await self.users.get_by_email(email):
            raise EmailAlreadyRegisteredError
        user = User(email=email, hashed_password=await hash_password(data.password))
        try:
            await self.users.add(user)
        except IntegrityError:
            # Два одновременных запроса с одним email: победил другой.
            await self.session.rollback()
            raise EmailAlreadyRegisteredError from None
        await self.session.commit()
        return user

    async def authenticate(self, email: str, password: str) -> User:
        """Проверяет пару email и пароль или бросает InvalidCredentialsError."""
        user = await self.users.get_by_email(email.lower())
        if user is None:
            await verify_password(password, DUMMY_HASH)
            raise InvalidCredentialsError
        if not await verify_password(password, user.hashed_password):
            raise InvalidCredentialsError
        return user

    async def login(self, email: str, password: str) -> Token:
        """Проверяет учётные данные и выпускает access-токен."""
        user = await self.authenticate(email, password)
        return Token(access_token=create_access_token(user.id))

    async def get_user(self, user_id: int) -> User | None:
        """Возвращает пользователя по id для зависимости get_current_user."""
        return await self.users.get(user_id)
