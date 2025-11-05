from config import get_auth_data
from jose import jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from app.users.dao import UserDAO
from pydantic import EmailStr

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# хэширует пароль
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# проверяет соответствие введенного пароля и хэшированного пароля.
def verify_password(password: str, hashed_password: str) -> bool:
    return pwd_context.verify(password, hashed_password)

# создает JWT‑токен с заданными данными и сроком действия
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=30)
    to_encode.update({"exp": expire})
    auth_data = get_auth_data()
    # кодируем токен по переменным окружения
    encode_jwt = jwt.encode(to_encode, auth_data["secret_key"], algorithm=auth_data['algorithm'])
    return encode_jwt

# проверяет наличие пользователя и корректность его пароля.
async def authenticate_user(email: EmailStr, password: str):
    user = await UserDAO.get_by_something(email=email)
    if not user or not verify_password(password=password, hashed_password=user.hashed_password):
        return None
    return user