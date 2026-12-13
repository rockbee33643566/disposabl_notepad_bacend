from fastapi import HTTPException, status
from sqlalchemy import exists, select
from sqlalchemy.exc import IntegrityError

from bacend.db import AsyncSessionLocal
from bacend.logger import get_logger
from bacend.models import UserBase
from bacend.schemas.user import CreateUserPost

logger = get_logger(__name__)


async def add_user(user: CreateUserPost) -> int:
    user_create = UserBase(user_name=user.name, hash=user.hash)
    async with AsyncSessionLocal() as session:
        try:
            session.add(user_create)

            await session.commit()
        except IntegrityError:
            await session.rollback()

            logger.warning("Конфликт: хеш %s уже используется", user.hash)

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Этот хеш уже используется. Сгенерируйте другой.",
            )

        statement = select(UserBase.id).where(UserBase.hash == user.hash)
        id = await session.scalar(statement)

    if id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Не удалось получить идентификатор пользователя после добавления.",
        )

    return id


async def is_user_exists(user_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        statement = select(exists().where(UserBase.id == user_id))
        is_user = bool(await session.scalar(statement))

    return is_user


async def authentication(sender_hash: str) -> int:
    async with AsyncSessionLocal() as session:
        statement = select(UserBase.id).where(UserBase.hash == sender_hash)
        id = await session.scalar(statement)

    if id is None:
        logger.warning("Аутентификация не удалась: хеш %s не найден", sender_hash)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не идентифицирован.",
        )

    return id
