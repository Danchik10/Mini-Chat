import pytest
from unittest.mock import patch, MagicMock
from tests.conftest import test_client, test_user_reg_data1, test_user_reg_data2, test_user_log_data, test_message_data

from app.chat.views import send_message, get_message_history
from app.chat.schemas import MessageCreate, MessageRead
from app.users.schemas import UserData

test_chat_cases = [
    # удачное сообщение
    (
        UserData(id=2, name='Emil', password='emil2504', email='emil2504@gmail.com'),
        {
            "sender_id": 2,
            "recipient_id": 1,
            "content": "Hello, bro"
        },
        {"recipient_id" : 1, "content": "Hello, bro", "message": "Message saved!"},
        2,  # notify_user call count
        False,  # should fail?
    ),
    # удачная отправка самому себе
    (
        UserData(id=2, name='Emil', password='emil2504', email='emil2504@gmail.com'),
        {
            "sender_id": 2,
            "recipient_id": 2,
            "content": "Hello, bro"
        },
        {"recipient_id": 2, "content": "Hello, bro", "message": "Message saved!"},
        2,  # notify_user call count
        False,  # should fail?
    )
]

# модульные (unittests)
class TestUnitChat:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("user_data, message_data, message_res_data, notify_call_count, should_fail", test_chat_cases)
    @patch("app.chat.views.get_current_user")
    @patch("app.chat.views.MessagesDao.create_add")
    @patch("app.chat.views.notify_user")
    async def test_send_message(self, notify_mock: MagicMock, messages_create_mock: MagicMock, current_user_mock: MagicMock,
                                user_data, message_data, message_res_data, notify_call_count, should_fail):
        notify_mock.return_value = None
        messages_create_mock.return_value = None
        current_user_mock.return_value = user_data

        message_creation = MessageCreate(recipient_id=message_data["recipient_id"], content=message_data["content"])

        send_mess = await send_message(message_creation, current_user_mock.return_value)
        assert send_mess == message_res_data

        # Проверяем вызовы моков
        messages_create_mock.assert_called_once_with(
            sender_id=message_data["sender_id"],  # Должен быть ID текущего пользователя (2), а не 1
            recipient_id=message_data["recipient_id"],  # Должен быть recipient_id из message_creation
            content=message_data["content"]  # Должен быть контент из message_creation
        )

        # проверяем, что notify_user был вызван дважды
        assert notify_mock.call_count == notify_call_count
        # проверяем что получателю пришло сообщение
        notify_mock.assert_any_call(2, message_data)

    @pytest.mark.asyncio
    @patch("app.chat.views.get_current_user")
    @patch("app.chat.views.MessagesDao.get_message_between_users")
    async def test_get_message_history(self, get_message_mock: MagicMock, current_user_mock: MagicMock, test_user_data):
        get_message_mock.return_value = [MessageRead(id=17, sender_id=4, recipient_id=3, content="hello, dehudud"),
                                         MessageRead(id=18, sender_id=3, recipient_id=4, content="hi, how are you?")]
        current_user_mock.return_value = UserData.model_validate(test_user_data)

        message_history = await get_message_history(user_id=3, current_user=current_user_mock.return_value)
        assert message_history == get_message_mock.return_value

        get_message_mock.assert_called_once_with(user_id_1=3, user_id_2=1)

# интеграционные
class TestIntegrChat:
    @pytest.mark.asyncio
    async def test_send_message_get_history(self, test_client, test_user_reg_data1, test_user_reg_data2, test_user_log_data, test_message_data):
        # регистрация
        response1 = await test_client.post("/auth/registration/", json=test_user_reg_data1)
        response2 = await test_client.post("/auth/registration/", json=test_user_reg_data2)
        assert response1.status_code == 200
        assert response2.status_code == 200
        # аутентификация
        response3 = await test_client.post("/auth/login/", json=test_user_log_data)
        assert response3.status_code == 200
        # отправка сообщения
        response4 = await test_client.post("/message/message_add/", json=test_message_data)

        assert response4.status_code == 200
        assert response4.json() == {"recipient_id" : 2, "content": "Hi, bro!", "message": "Message saved!"}
        # история сообщений
        response5 = await test_client.get("/message/2/")
        assert response5.status_code == 200
        assert len(response5.json()) == 1

