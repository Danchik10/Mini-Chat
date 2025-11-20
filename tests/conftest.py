import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from main import app
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from database import Base
from app.users.models import User
from app.chat.models import Message

test_db_url = "sqlite+aiosqlite:///db.sqlite3"

test_engine = create_async_engine(
    test_db_url,
    connect_args={"check_same_thread": False},
)

test_async_session_maker = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


# на уровне каждой функции используем тест
@pytest.fixture(scope="session", autouse=True)
async def setup_db():
    async with test_engine.begin() as test_session:
        await test_session.run_sync(Base.metadata.create_all) # создаём таблицы
        yield                                                 # отдаёт управление pytest,который прогонит все тесты
        await test_session.run_sync(Base.metadata.drop_all)   # удаляет данные в таблицах

        #await test_session.run_sync(Base.metadata.create_all)


# чтобы мог делать запросы на endpoints (синхронно)
# @pytest.fixture
# def test_client():
#     return TestClient(app)
@pytest.fixture
async def test_client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac    # обеспечивает правильное управление жизненным циклом тестового клиента и его передачу в тестовые функции.
#Передача клиента в тесты: yield "возвращает" клиент ac тестовым функциям. Тесты получают готовый к работе клиент
# Управление ресурсами
#Код ДО yield выполняется ПЕРЕД тестом
#Код ПОСЛЕ yield выполняется ПОСЛЕ теста


@pytest.fixture
async def test_user_reg_data1():
    return {
        "email": "dany@gmail.com", "password": "dany0101", "password_check": "dany0101", "name": "Dany"
    }

@pytest.fixture
async def test_user_reg_data2():
    return {
        "email": "emil@gmail.com", "password": "emil2504", "password_check": "emil2504", "name": "Emil"
    }

@pytest.fixture
async def test_user_data():
    return {
        'id':1, 'name':'Dany', 'password':'dany0101', 'email':'dany@gmail.com'
    }

@pytest.fixture
async def test_user_log_data():
    return {
        'email':'dany@gmail.com', 'password':'dany0101'
    }

@pytest.fixture
async def test_message_data():
    return {
        "recipient_id": 2,
        "content": "Hi, bro!"
    }

class FakeResponse:
    def __init__(self):
        self.cookies = {}
        self.deleted = {}

    def set_cookie(self, key, value, httponly=False):
        self.cookies[key] = (value, httponly)

    def delete_cookie(self, key):
        self.deleted[key] = True
