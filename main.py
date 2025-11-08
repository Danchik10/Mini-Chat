from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.users.views import router as user_router
from app.chat.views import router as message_router
from exceptions import TokenNoFoundException, TokenExpiredException

from app.users.router import router as auth_router
from app.chat.router import router as chat_router
from app.chat.websockets import router as websocket_router

app = FastAPI()

# настраиваем статические файлы
app.mount("/static", StaticFiles(directory='app/static'), name='static') # подприложение StaticFiles обслуживает все запросы пути /static

app.include_router(user_router)
app.include_router(message_router)

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(websocket_router)

@app.get("/")
async def redirect_to_auth():
    return RedirectResponse(url="/pages/login/")

# оба исключения перенаправляют пользователя на страницу авторизации, если токен истек или не найден
@app.exception_handler(TokenNoFoundException)
@app.exception_handler(TokenExpiredException)
async def handle_token_exception():
    return RedirectResponse(url='/pages/login/')

