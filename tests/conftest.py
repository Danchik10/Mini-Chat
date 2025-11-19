import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from main import app
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from database import Base
from app.users.models import User

test_db_url = "sqlite+aiosqlite:///db.sqlite3"

test_engine = create_async_engine(
    test_db_url,
    connect_args={"check_same_thread": False},
)

test_async_session_maker = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


# на уровне каждой функции используем тест
@pytest.fixture(scope="function", autouse=True)
async def setup_db():
    async with test_engine.begin() as test_session:
        await test_session.run_sync(Base.metadata.drop_all)
        await test_session.run_sync(Base.metadata.create_all)


# чтобы мог делать запросы на endpoints
# @pytest.fixture
# def test_client():
#     return TestClient(app)
@pytest.fixture
async def test_client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac    # обеспечивает правильное управление жизненным циклом тестового клиента и его передачу в тестовые функции.

@pytest.fixture
async def test_user_data():
    return {
        'id':4, 'name':'milana', 'password':'mila1610', 'email':'milana@gmail.com'
    }

class FakeResponse:
    def __init__(self):
        self.cookies = {}
        self.deleted = {}

    def set_cookie(self, key, value, httponly=False):
        self.cookies[key] = (value, httponly)

    def delete_cookie(self, key):
        self.deleted[key] = True
