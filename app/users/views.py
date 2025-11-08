from fastapi import APIRouter, Response
from app.users.schemas import UserAuth, UserReg, UserRead
from app.users.auth import get_password_hash, authenticate_user, create_access_token
from app.users.dao import UserDAO
from exceptions import IncorrectEmailOrPasswordException, UserAlreadyExistsException, PasswordMismatchException
from typing import List

router = APIRouter(prefix='/auth', tags=['Auth'])

@router.post("/login/")
async def login(response: Response, user_in: UserAuth):
    auth_user = await authenticate_user(email=user_in.email, password=user_in.password)
    if not auth_user:
        raise IncorrectEmailOrPasswordException
    access_token = create_access_token({"sub": str(auth_user.id)})  # вписываем данные которые будут в payload в токене
    response.set_cookie(key="user_access_token", value=access_token, httponly=True)
    return {"token": access_token}

@router.post("/registration/")
async def registration(user_in: UserReg):
    auth_user = await authenticate_user(email=user_in.email, password=user_in.password)
    if auth_user:
        raise UserAlreadyExistsException
    if user_in.password!=user_in.password_check:
        raise PasswordMismatchException
    hashed_password = get_password_hash(user_in.password)
    await UserDAO.create_add(email=user_in.email, hashed_password=hashed_password, name=user_in.name)
    return {"message": "Вы успешно зарегистрированы!"}

@router.post("/logout/")
async def logout(response: Response):
    response.delete_cookie(key="user_access_token")
    return {"message": "Вы вышли из системы"}


@router.get("/all_users/")
async def get_all_users() -> List[UserRead]:
    users = await UserDAO.get_all()
    return [UserRead.model_validate({"id": user.id, "name": user.name}) for user in users]

