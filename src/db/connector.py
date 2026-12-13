from datetime import datetime

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.db.context import AuthContext, EmailContext, ReceiptContext, StateContext
from src.db.orm import Authentication, Email, ReceiptDetail, State


class AuthenticationConnector:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def add(self, auth: AuthContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = insert(Authentication).values(**auth.model_dump())
            await session.execute(stmt)
            await session.commit()

    async def get(self, email: str) -> AuthContext:
        async with self._session_factory.begin() as session:
            stmt = select(Authentication).where(Authentication.email == email)
            rows = await session.execute(stmt)
            result = rows.scalar_one()
            return AuthContext.model_validate(result)

    async def delete(self, email: str) -> None:
        async with self._session_factory.begin() as session:
            stmt = delete(Authentication).where(Authentication.email == email)
            await session.execute(stmt)
            await session.commit()

    async def update(self, auth: AuthContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = (
                update(Authentication)
                .where(Authentication.email == auth.email)
                .values(**auth.model_dump())
            )
            await session.execute(stmt)
            await session.commit()


class EmailConnector:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def add(self, email: EmailContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = insert(Email).values(**email.model_dump())
            await session.execute(stmt)
            await session.commit()

    async def get(self, email: str) -> EmailContext:
        async with self._session_factory.begin() as session:
            stmt = select(Email).where(Email.sender_email == email)
            rows = await session.execute(stmt)
            result = rows.scalar_one()
            return EmailContext.model_validate(result)

    async def delete(self, email: str) -> None:
        async with self._session_factory.begin() as session:
            stmt = delete(Email).where(Email.sender_email == email)
            await session.execute(stmt)
            await session.commit()

    async def update(self, email: EmailContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = (
                update(Email)
                .where(Email.sender_email == email.sender_email)
                .values(**email.model_dump())
            )
            await session.execute(stmt)
            await session.commit()


class ReceiptConnector:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def add(self, receipt: ReceiptContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = insert(ReceiptDetail).values(**receipt.model_dump())
            await session.execute(stmt)
            await session.commit()

    async def get(self, id: str) -> ReceiptContext:
        async with self._session_factory.begin() as session:
            stmt = select(ReceiptDetail).where(ReceiptDetail.id == id)
            rows = await session.execute(stmt)
            result = rows.scalar_one()
            return ReceiptContext.model_validate(result)

    async def delete(self, id: str) -> None:
        async with self._session_factory.begin() as session:
            stmt = delete(ReceiptDetail).where(ReceiptDetail.id == id)
            await session.execute(stmt)
            await session.commit()

    async def update(self, receipt: ReceiptContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = (
                update(ReceiptDetail)
                .where(ReceiptDetail.id == receipt.id)
                .values(**receipt.model_dump())
            )
            await session.execute(stmt)
            await session.commit()


class StateConnector:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def add(self, state: StateContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = insert(State).values(
                **state.model_dump(exclude={"created_at"}), created_at=datetime.now()
            )
            await session.execute(stmt)
            await session.commit()

    async def get(self, email: str) -> StateContext | None:
        async with self._session_factory.begin() as session:
            result = await session.get(State, email)
            if not result:
                return None
            return StateContext.model_validate(result)

    async def delete(self, email: str) -> None:
        async with self._session_factory.begin() as session:
            stmt = delete(State).where(State.user_email == email)
            await session.execute(stmt)
            await session.commit()

    async def update(self, state: StateContext) -> None:
        async with self._session_factory.begin() as session:
            stmt = (
                update(State)
                .where(State.user_email == state.user_email)
                .values(
                    **state.model_dump(exclude={"updated_at"}),
                    updated_at=datetime.now(),
                )
            )
            await session.execute(stmt)
            await session.commit()
