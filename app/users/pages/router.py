from fastapi.templating import Jinja2Templates
from fastapi import APIRouter, Request

router = APIRouter(prefix='/pages', tags=['Фронтенд'])

templates = Jinja2Templates(directory="app/users/templates")

@router.get("/registration/")
async def reg(request: Request):
    return templates.TemplateResponse(name="registration.html", context={"request": request})

@router.get("/login/")
async def log(request: Request):
    return templates.TemplateResponse(name="login.html", context={"request": request})