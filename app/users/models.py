from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String
from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from chat.models import Message

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)

    # message: Mapped["Message"] = relationship(back_populates="users")

    def __str__(self):
        return f"User: {self.id} {self.name}"

    def __repr__(self):
        return str(self)