from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.users.views import router as user_router
from exceptions import TokenNoFoundException, TokenExpiredException

from app.users.pages.router import router as auth_router


app = FastAPI()

# настраиваем статические файлы
app.mount("/static", StaticFiles(directory='app/static'), name='static') # подприложение StaticFiles обслуживает все запросы пути /static

app.include_router(user_router)
app.include_router(auth_router)

@app.get("/")
async def redirect_to_auth():
    return RedirectResponse(url="/auth")

# оба исключения перенаправляют пользователя на страницу авторизации, если токен истек или не найден
@app.exception_handler(TokenNoFoundException)
@app.exception_handler(TokenExpiredException)
async def handle_token_exception():
    return RedirectResponse(url='/auth')

