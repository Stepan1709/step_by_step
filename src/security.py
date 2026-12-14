"""Хеширование паролей и JWT-токены."""

import asyncio
from datetime import UTC, datetime, timedelta

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from src.config import ACCESS_TOKEN_EXPIRE_MINUTES, JWT_ALGORITHM, SECRET_KEY

_password_hash = PasswordHash.recommended()

# Хеш-пустышка: проверяем по нему пароль, когда пользователь не найден,
# чтобы время ответа не выдавало, существует ли email.
DUMMY_HASH = _password_hash.hash("dummy-password")


async def hash_password(password: str) -> str:
    """Хеширует пароль в отдельном потоке (Argon2 нагружает процессор)."""
    return await asyncio.to_thread(_password_hash.hash, password)


async def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Сверяет пароль с хешем в отдельном потоке."""
    return await asyncio.to_thread(
        _password_hash.verify, plain_password, hashed_password
    )


def create_access_token(user_id: int) -> str:
    """Выпускает подписанный access-токен с claims sub и exp."""
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> int | None:
    """Возвращает id пользователя из токена или None, если токен недействителен."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return int(payload["sub"])
    except (InvalidTokenError, KeyError, ValueError):
        return None
