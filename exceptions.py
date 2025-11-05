from fastapi import HTTPException, status

class TokenNoFoundException(HTTPException):
    def __init__(self):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен не найден')

class TokenExpiredException(HTTPException):
    def __init__(self):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен истёк')


IncorrectEmailOrPasswordException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Неверная почта или пароль')
UserAlreadyExistsException = HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Пользователь уже существует')
PasswordMismatchException = HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Пароли не совпадают')
NoUserIdException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Не найден id пользователя')
NoUserException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Пользователь не найден')
NoJWTException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Невалидный токен')