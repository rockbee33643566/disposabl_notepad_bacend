from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from bacend.db import Base


class MessageBase(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    recipient_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    text: Mapped[str] = mapped_column(Text())
    time: Mapped[int] = mapped_column()
    used_notepad: Mapped[int | None] = mapped_column()
    is_readed: Mapped[bool] = mapped_column(default=False)
