import asyncio

import pytest
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.core.audit.context import audit_suppressed
from app.models.note import Note
from app.models.user import User
from app.repositories.note_repo import NoteRepository

LIMIT = 3
ATTEMPTS = 8
EMAIL = "note-race@example.com"

SessionFactory = async_sessionmaker[AsyncSession]


@pytest.fixture
def factory(engine: AsyncEngine) -> SessionFactory:
    return async_sessionmaker(engine, expire_on_commit=False)


async def _add(factory: SessionFactory, owner_id: int, text: str) -> Note | None:
    async with factory() as session:
        stored = await NoteRepository(session).create_within_limit(
            Note(text=text, owner_id=owner_id), LIMIT
        )
        await session.commit()
        return stored


async def test_parallel_creates_cannot_pass_the_limit(factory: SessionFactory) -> None:
    async with factory() as session:
        owner = User(email=EMAIL, hashed_password="x")
        session.add(owner)
        await session.commit()
        owner_id = owner.id

    try:
        results = await asyncio.gather(
            *(_add(factory, owner_id, f"note {n}") for n in range(ATTEMPTS))
        )

        assert sum(1 for stored in results if stored is not None) == LIMIT
        async with factory() as session:
            kept = await session.execute(select(Note).where(Note.owner_id == owner_id))
            assert len(kept.scalars().all()) == LIMIT
    finally:
        with audit_suppressed():
            async with factory() as session:
                await session.execute(delete(User).where(User.email == EMAIL))
                await session.commit()
