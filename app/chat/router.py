from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from app.users.dependencies import get_current_user
from app.users.dao import UserDAO
from typing import Annotated
from app.users.schemas import UserData

router = APIRouter(prefix="/chat", tags=['Фронтенд'])

templates = Jinja2Templates(directory="app/chat/templates")

# получение страницы чата
@router.get("/")
async def get_chat_page(request: Request, user_data: Annotated[UserData, Depends(get_current_user)]):
    users_all = await UserDAO.get_all()
    return templates.TemplateResponse(name="chat.html", context={"request": request, "user_data": user_data, "users_all": users_all})



