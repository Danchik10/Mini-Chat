from fastapi import APIRouter, HTTPException, status, Response
from users.schemas import UserAuth, UserReg
from users.auth import get_password_hash, authenticate_user, create_access_token
from users.dao import UserDAO

router = APIRouter(prefix='/auth', tags=['Auth'])

@router.post("/login/")
async def login(response: Response, user_in: UserAuth):
    auth_user = await authenticate_user(email=user_in.email, password=user_in.password)
    if not auth_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Неверный email или пароль')
    access_token = create_access_token({"sub": str(auth_user.id)})
    response.set_cookie(key="user_access_token", value=access_token, httponly=True)
    return {"token": access_token}

@router.post("/registration/")
async def registration(user_in: UserReg):
    auth_user = await authenticate_user(email=user_in.email, password=user_in.password)
    if auth_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Пользователь уже существует')
    if user_in.password!=user_in.password_check:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Пароли не совпадают')
    hashed_password = get_password_hash(user_in.password)
    await UserDAO.create_add(email=user_in.email, password=hashed_password, name=user_in.name)
    return {"message": "Вы успешно зарегистрированы!"}

@router.post("/logout/")
async def logout(response: Response):
    response.delete_cookie(key="user_access_token")
    return {"message": "Вы вышли из системы"}

