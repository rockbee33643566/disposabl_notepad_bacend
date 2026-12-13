from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from bacend.db import Base


class UserBase(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_name: Mapped[str] = mapped_column(String())
    hash: Mapped[str] = mapped_column(String(), unique=True)
