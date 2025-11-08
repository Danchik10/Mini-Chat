from database import async_session_maker
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError


# позволяет писать универсальные запросы к бд для всех моделей. Также абстрагирует запросы и не нагружаем роутеры
class BaseDAO:
    model = None

    # создание и добавление в бд
    @classmethod
    async def create_add(cls, **values):
        async with async_session_maker() as session:
            query = cls.model(**values)
            session.add(query)
            try:
                await session.commit()
            except SQLAlchemyError as e:
                await session.rollback()
                raise e
            return query

    @classmethod
    async def get_all(cls, **filter_by):
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            res = await session.execute(query)
            return res.scalars().all()

    @classmethod
    async def get_by_id(cls, id: int):
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(id=id)
            res = await session.execute(query)
            res_orm = res.scalar_one_or_none()
            return res_orm

    @classmethod
    async def get_by_something(cls, **filter_by):
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            res = await session.execute(query)
            res_orm = res.scalar_one_or_none()
            return res_orm