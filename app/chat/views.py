from fastapi import APIRouter, Depends
from app.chat.dao import MessagesDao
from app.users.dependencies import get_current_user
from typing import Annotated, List
from app.users.schemas import UserData
from app.chat.schemas import MessageRead, MessageCreate

router = APIRouter(prefix='/message', tags=['Chat'])

# получение истории общения между пользователями.
# получение сообщения из бд
@router.get("/{user_id}/")
async def get_message_history(user_id: int, current_user: Annotated[UserData, Depends(get_current_user)]) -> List[MessageRead]:
    message = await MessagesDao.get_message_between_users(user_id_1=user_id, user_id_2=current_user.id) or []
    return message

# добавление сообщения в базу данных
@router.post("/message_add/")
async def send_message(message_in: MessageCreate, user_data: Annotated[UserData, Depends(get_current_user)]):
    await MessagesDao.create_add(sender_id=user_data.id, recipient_id=message_in.recipient_id, content=message_in.content)
    return {"recipient_id" : message_in.recipient_id, "content": message_in.content, "message": "Message saved!"}