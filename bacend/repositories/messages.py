import time

from fastapi import status
from fastapi.exceptions import HTTPException
from sqlalchemy import delete, select, update
from sqlalchemy.exc import SQLAlchemyError

from bacend.db import AsyncSessionLocal
from bacend.logger import get_logger
from bacend.models import MessageBase
from bacend.schemas.message import Message, MessageSend, MessagesGet

logger = get_logger(__name__)


async def create_message(message: MessageSend, sender_id: int) -> int:
    mes = MessageBase(
        sender_id=sender_id,
        recipient_id=message.recipient_id,
        text=message.text,
        time=int(time.time()),
        used_notepad=message.used_notepad,
    )

    async with AsyncSessionLocal() as session:
        try:
            session.add(mes)
            await session.flush()
            id = mes.id
            await session.commit()

        except SQLAlchemyError:
            await session.rollback()
            logger.error("Не удалось вставить сообщение в базу данных")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось вставить сообщение в базу данных.",
            )
    return id


async def get_messages(user_id: int) -> MessagesGet:
    async with AsyncSessionLocal() as session:
        statement = select(
            MessageBase.text,
            MessageBase.sender_id,
            MessageBase.used_notepad,
            MessageBase.time,
        ).where(MessageBase.recipient_id == user_id, ~MessageBase.is_readed)
        result = await session.execute(statement)
        rows = result.all()

    return MessagesGet(
        messages=[
            Message(
                text=row.text,
                sender_id=row.sender_id,
                used_notepad=row.used_notepad,
                time=row.time,
            )
            for row in rows
        ]
    )


async def read_messages(recipient_id: int) -> None:
    async with AsyncSessionLocal() as session:
        statement = (
            update(MessageBase)
            .where(MessageBase.recipient_id == recipient_id, ~MessageBase.is_readed)
            .values(is_readed=True)
        )

        await session.execute(statement)
        await session.commit()


async def delete_read_messages() -> None:
    async with AsyncSessionLocal() as session:
        statement = delete(MessageBase).where(MessageBase.is_readed)
        await session.execute(statement)
        await session.commit()
