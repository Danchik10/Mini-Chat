import pytest
from tests.conftest import FakeResponse, test_client, test_user_log_data, test_user_reg_data1, test_async_session_maker
from sqlalchemy import select
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock
from app.users.views import registration, login, logout
from app.users.schemas import UserReg, UserAuth, UserData
from app.users.dependencies import get_current_user
from app.users.models import User
from exceptions import (UserAlreadyExistsException, PasswordMismatchException, IncorrectEmailOrPasswordException, NoJWTException,
                        TokenExpiredException, NoUserIdException)


test_reg_cases = [
    # successful_registration
    (
         {
            "email": "dany1@gmail.com",
            "password": "dan0101",
            "password_check": "dan0101",
            "name": "dany"
        },
        None,
        {"message": "Вы успешно зарегистрированы!"},
        None
    ),
    # user_exists
    (
         {
            "email": "dany1@gmail.com",
            "password": "dan0101",
            "password_check": "dan0101",
            "name": "dany"
        },
        MagicMock(),  # вернёт пользователя
        None ,
        UserAlreadyExistsException
    ),
    # password_missmatch
    (
        {
            "email": "dany1@gmail.com",
            "password": "dan0101",
            "password_check": "dan01010dcmncjn",
            "name": "dany"
        },
        None,
        None,
        PasswordMismatchException
    )
]

test_log_cases = [
    (
        # успешный вход
        {
            "email": "dany1@gmail.com",
            "password": "dan0101"
        },
        MagicMock(),  # вернётся user
        "access.token.string",
        None  # нет исключения
    ),
    (
        # пользователь не найден
        {
            "email": "dany1@gmail.com",
            "password": "dan0101"
        },
        None,
        None,
        IncorrectEmailOrPasswordException
    ),
    (
        # неверный пароль
        {
            "email": "dfuhjdnc@gmail.com",
            "password": "hsbcbj"
        },
        None,
        None,
        IncorrectEmailOrPasswordException
    ),
]

# модульные тесты(unittests)
class TestUnitAuthUser:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("user_data, user_auth, expected_result, should_raise", test_reg_cases)
    @patch("app.users.views.authenticate_user") # заменяем реальный API-запрос на мок
    @patch("app.users.views.get_password_hash")
    @patch("app.users.views.UserDAO.create_add")
    async def test_registration(self, user_create_mock: MagicMock, get_password_hash_mock: MagicMock, authenticate_user_mock: MagicMock,
                          user_data, user_auth, expected_result, should_raise):
        # заглушаем моки
        user_create_mock.return_value = None
        get_password_hash_mock.return_value = "hashed_password"
        authenticate_user_mock.return_value = user_auth

        user_data_in = UserReg.model_validate(user_data, from_attributes=True)

        if should_raise:
            with pytest.raises(should_raise):
                await registration(user_data_in)
        else:
        # вызов тестируемой функции
            registr = await registration(user_data_in)
            assert registr == expected_result


    @pytest.mark.asyncio
    @pytest.mark.parametrize("user_data, user_auth, token_value, should_raise", test_log_cases)
    @patch("app.users.views.authenticate_user")
    @patch("app.users.views.create_access_token")
    async def test_login(self, access_token: MagicMock, auth_user: MagicMock, user_data, user_auth, token_value, should_raise):
        access_token.return_value = token_value
        auth_user.return_value = user_auth

        user_in = UserAuth.model_validate(user_data)
        fake_response = FakeResponse()

        if should_raise:
            with pytest.raises(should_raise):
                await login(fake_response, user_in)
        else:
            log = await login(fake_response, user_in)
            assert log == {"token": token_value}
            assert fake_response.cookies["user_access_token"][0] == token_value

    @pytest.mark.asyncio
    async def test_logout(self):
        fake_response = FakeResponse()
        user_logout = await logout(fake_response)

        assert fake_response.deleted["user_access_token"] is True
        assert user_logout == {"message": "Вы вышли из системы"}


test_current_user_case = [
    # удачно найден user по токену
    (
        {"secret_key": "test_secret", "algorithm": "HS256"},
        "mytoken",
        {"sub": "2", "exp": int((datetime.now(timezone.utc) + timedelta(hours=1)).timestamp())},
        None,
    ),
    (
        {"secret_key": "test_secretfjnvjmk", "algorithm": "HS256"},
        "mytokendkmcm",
        None,
        NoJWTException,
    ),
    (
        {"secret_key": "test_secretfjnvjmk", "algorithm": "HS256"},
        "mytokendkmcm",
        None,
        TokenExpiredException,
    ),
    (
        {"secret_key": "test_secret", "algorithm": "HS256"},
        "mytoken",
        {"sub": "66666", "exp": int((datetime.now(timezone.utc) + timedelta(hours=1)).timestamp())},
        NoUserIdException,  # "sub" : "id"
    )
]

class TestUnitCurrentUser:
    @pytest.mark.asyncio
    @pytest.mark.xfail(reason="Неверная проверка для исключений")
    @pytest.mark.parametrize("auth_data, token, expiration, should_raise", test_current_user_case)
    @patch("app.users.dependencies.get_token")
    @patch("app.users.dependencies.get_auth_data")
    @patch("app.users.dependencies.UserDAO.get_by_id")
    async def test_get_current_user(self, get_user_id_mock: MagicMock, get_auth_data_mock: MagicMock, get_user_token_mock: MagicMock,
                                    auth_data, token, expiration, should_raise, test_user_data):
        get_user_id_mock.return_value = UserData.model_validate(test_user_data)
        get_auth_data_mock.return_value = auth_data
        get_user_token_mock.return_value = token

        # Создаем валидный payload с будущим expiration
        payload = expiration

        # Мокаем jwt.decode чтобы вернуть наш payload
        with patch("app.users.dependencies.jwt.decode") as jwt_decode_mock:
            jwt_decode_mock.return_value = payload

            if should_raise:
                with pytest.raises(should_raise):
                    await get_current_user(get_user_token_mock.return_value)
            else:
                current_user = await get_current_user(get_user_token_mock.return_value)
                assert current_user == get_user_id_mock.return_value

# интеграционные
class TestIntegrAuth:
    # регистрация + добавление в бд созданного пользователя
    @pytest.mark.asyncio
    async def test_reg(self, test_client, test_user_reg_data1):
        response1 = await test_client.post("/auth/registration/", json=test_user_reg_data1)

        assert response1.status_code == 200
        assert response1.json() == {"message": "Вы успешно зарегистрированы!"}
        # проверка создания записи в бд
        async with test_async_session_maker() as session:
            query = select(User).filter_by(email="dany@gmail.com")
            res = await session.execute(query)
            user = res.scalar_one_or_none()
            assert user.hashed_password is not None
            assert user.name == 'Dany'

        # попытка зарегать существующего пользователя
        response2 = await test_client.post("/auth/registration/", json=test_user_reg_data1)
        assert response2.status_code == 409
        assert 'detail' in response2.json()

    @pytest.mark.asyncio
    async def test_reg_password_mismatch(self, test_client):
        user_pass_mismatch_data = {"email": "nurlana@gmail.com", "password": "nurlana0304", "password_check": "soijdnnd", "name": "Nurlana"}
        response = await test_client.post("/auth/registration/", json=user_pass_mismatch_data)
        assert response.status_code == 409
        assert 'detail' in response.json()

class TestIntegrFullAuth:
    @pytest.mark.asyncio
    async def test_registration_and_login(self, test_client, test_user_reg_data1, test_user_log_data):
        # регистрация
        response1 = await test_client.post("/auth/registration/", json=test_user_reg_data1)
        assert response1.status_code == 200
        assert response1.json() == {"message": "Вы успешно зарегистрированы!"}
        # аутентификация
        response2 = await test_client.post("/auth/login/", json=test_user_log_data)
        assert response2.status_code == 200
        assert 'token' in response2.json()
        assert 'token' is not None
        # куки
        assert "user_access_token" in response2.cookies