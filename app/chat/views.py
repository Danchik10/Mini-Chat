from fastapi import APIRouter, Depends
from app.chat.dao import MessagesDao
from app.users.dependencies import get_current_user
from typing import Annotated, List
from app.users.schemas import UserData
from app.chat.schemas import MessageRead, MessageCreate
from app.chat.websockets import notify_user

router = APIRouter(prefix='/message', tags=['Chat'])


# добавление сообщения в базу данных
@router.post("/message_add/")
async def send_message(message_in: MessageCreate, current_user: Annotated[UserData, Depends(get_current_user)]):
    # добавляем новое сообщение в базу данных
    await MessagesDao.create_add(sender_id=current_user.id, recipient_id=message_in.recipient_id, content=message_in.content)
    message_data = {
        "sender_id": current_user.id,  # только находясь в акке можно отправлять сообщения
        "recipient_id": message_in.recipient_id,
        "content": message_in.content
    }
    # уведомляем отправителя: Отправитель - получит уведомление сразу (он же онлайн)
    await notify_user(current_user.id, message_data)
    # уведомляем получателя: Получатель - получит уведомление только, когда зайдёт в чат. Сообщение в бд
    await notify_user(message_in.recipient_id, message_data)
    return {"recipient_id" : message_in.recipient_id, "content": message_in.content, "message": "Message saved!"}


# получение истории общения между пользователями.
# получение сообщения из бд
@router.get("/{user_id}/")   # передаём получателя
async def get_message_history(user_id: int, current_user: Annotated[UserData, Depends(get_current_user)]) -> List[MessageRead]:
    message = await MessagesDao.get_message_between_users(user_id_1=user_id, user_id_2=current_user.id) or []
    return message