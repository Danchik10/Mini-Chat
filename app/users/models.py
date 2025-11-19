from database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)


    def __str__(self):
        return f"User: {self.id} {self.name}"

    def __repr__(self):
        return str(self)