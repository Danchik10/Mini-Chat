from database import Base
from sqlalchemy import Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING

# if TYPE_CHECKING:
#     from users.models import User

class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sender_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    recipient_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    content: Mapped[str] = mapped_column(Text)

    # users: Mapped[List["User"]] = relationship(back_populates="message", uselist=True)

    def __str__(self):
        return f"Message: {self.id} {self.content}"

    def __repr__(self):
        return str(self)