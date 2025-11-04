from fastapi import Request, HTTPException, status, Depends
from jose import jwt
from config import get_auth_data
from datetime import datetime, timezone
from users.dao import UserDAO

def get_token(request: Request):
    token = request.cookies.get("user_access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен не найден')
    return token

async def get_current_user(token: Depends(get_token)):
    # декодируем токен по переменным окружения
    try:
        auth_data = get_auth_data()
        payload = jwt.decode(token, auth_data['secret_key'], auth_data['algorithm'])
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Невалидный токен')
    # проверяем срок действия токена
    expire: str =  payload.get('exp')
    expire_time = datetime.fromtimestamp(int(expire), tz=timezone.utc)
    if (not expire) or (expire_time < datetime.now(timezone.utc)):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен истёк')
    # извлекаем id из токена
    user_id: str = payload.get("sub")  # в /login сделали так чтобы в токене в sub хранился id
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Не найден id пользователя')
    # после того как извлекли id из токена можем вывести данные пользователя из бд
    user = await UserDAO.get_by_id(id=int(user_id))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Пользователь не найден')
    return user