from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.users.views import router as user_router
from app.chat.views import router as message_router
from exceptions import TokenNoFoundException, TokenExpiredException

from app.users.router import router as auth_router
from app.chat.router import router as chat_router
from app.chat.websockets import router as websocket_router

app = FastAPI()

# настраиваем статические файлы
# Используем абсолютный путь относительно файла main.py
BASE_DIR = Path(__file__).parent
static_dir = BASE_DIR / "app" / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name='static') # подприложение StaticFiles обслуживает все запросы пути /static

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
async def handle_token_no_found_exception(request: Request, exc: TokenNoFoundException):
    return RedirectResponse(url='/pages/login/')

@app.exception_handler(TokenExpiredException)
async def handle_token_expired_exception(request: Request, exc: TokenExpiredException):
    return RedirectResponse(url='/pages/login/')