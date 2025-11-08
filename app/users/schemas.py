from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserReg(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: EmailStr = Field(..., description="Электронная почта")
    password: str = Field(..., min_length=5, max_length=50, description="Пароль, от 5 до 1000 знаков")
    password_check: str = Field(..., min_length=5, max_length=50, description="Пароль, от 5 до 1000 знаков")
    name: str = Field(..., min_length=3, max_length=50, description="Имя, от 3 до 50 символов")


class UserAuth(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: EmailStr = Field(..., description="почта", min_length=7, max_length=100)
    password: str = Field(..., min_length=5, max_length=50, description="Пароль, от 5 до 1000 знаков")

# для вывода пользователей в виде списка в users/views
class UserRead(BaseModel):
    id: int
    name: str = Field(..., min_length=3, max_length=50, description="Имя, от 3 до 50 символов")

# для аннотации с get_current_user
class UserData(UserRead):
    password: str = Field(..., min_length=5, max_length=50, description="Пароль, от 5 до 1000 знаков")
    email: EmailStr = Field(..., description="почта", min_length=7, max_length=100)
