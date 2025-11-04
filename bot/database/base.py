from typing import TypeVar, Type, List, Optional
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import IntegrityError
from bot.database.db import async_session

metadata = SQLModel.metadata

T = TypeVar("T", bound="BaseORM")


class BaseORM(SQLModel):
    """Async BaseORM with internal session handling"""

    @staticmethod
    async def _run_in_session(func, *args, **kwargs):
        async with async_session() as session:
            return await func(session, *args, **kwargs)

    # CREATE
    @classmethod
    async def create(cls: Type[T], **kwargs) -> T:
        async def inner(session: AsyncSession, **kw):
            obj = cls(**kw)
            session.add(obj)
            await session.commit()
            await session.refresh(obj)
            return obj
        return await cls._run_in_session(inner, **kwargs)

    # GET
    @classmethod
    async def get(cls: Type[T], **filters) -> Optional[T]:
        async def inner(session: AsyncSession, **fltrs):
            stmt = select(cls).filter_by(**fltrs)
            result = await session.exec(stmt)
            return result.first()
        return await cls._run_in_session(inner, **filters)

    # ALL
    @classmethod
    async def all(cls: Type[T], offset: int = 0, limit: int = 100) -> List[T]:
        async def inner(session: AsyncSession, offset=0, limit=100):
            stmt = select(cls).offset(offset).limit(limit)
            result = await session.exec(stmt)
            return result.all()
        return await cls._run_in_session(inner, offset=offset, limit=limit)

    # GET OR CREATE
    @classmethod
    async def get_or_create(cls: Type[T], defaults: dict = None, **kwargs) -> tuple[T, bool]:
        defaults = defaults or {}
        async def inner(session: AsyncSession, **kw):
            stmt = select(cls).filter_by(**kw)
            result = await session.exec(stmt)
            instance = result.first()
            if instance:
                return instance, False
            try:
                data = {**kw, **defaults}
                instance = cls(**data)
                session.add(instance)
                await session.commit()
                await session.refresh(instance)
                return instance, True
            except IntegrityError:
                await session.rollback()
                stmt = select(cls).filter_by(**kw)
                result = await session.exec(stmt)
                instance = result.first()
                return instance, False
        return await cls._run_in_session(inner, **kwargs)

    # UPDATE
    async def update(self, **kwargs) -> None:
        async def inner(session: AsyncSession, obj):
            for k, v in kwargs.items():
                setattr(obj, k, v)
            session.add(obj)
            await session.commit()
            await session.refresh(obj)
        await self._run_in_session(inner, self)

    # DELETE - Fixed to properly merge object before deletion
    async def delete(self) -> None:
        async def inner(session: AsyncSession, obj):
            merged_obj = await session.merge(obj)
            await session.delete(merged_obj)
            await session.commit()
        await self._run_in_session(inner, self)


    @classmethod
    async def filter(cls: Type[T], **filters) -> List[T]:
        async def inner(session: AsyncSession, **fltrs):
            stmt = select(cls).filter_by(**fltrs)
            result = await session.exec(stmt)
            return result.all()
        return await cls._run_in_session(inner, **filters)
