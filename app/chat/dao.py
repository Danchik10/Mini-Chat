from app.daos.base import BaseDAO
from app.chat.models import Message
from database import async_session_maker
from sqlalchemy import select, or_, and_

class MessagesDao(BaseDAO):
    model = Message

    # список сообщений между 2-мя пользователями
    @classmethod
    async def get_message_between_users(cls, user_id_1: int, user_id_2: int):
        async with (async_session_maker() as session):
            query = select(cls.model).filter(or_(and_(cls.model.sender_id == user_id_1, cls.model.recipient_id == user_id_2),
                                             or_(and_(cls.model.sender_id == user_id_2, cls.model.recipient_id == user_id_1)))
                                             ).order_by(cls.model.id)
            res = await session.execute(query)
            res_orm = res.scalars().all()
            return res_orm