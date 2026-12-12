from collections.abc import Sequence

from sqlalchemy import func, select

from app.models.note import Note
from app.models.user import User
from app.repositories.base import BaseRepository


class NoteRepository(BaseRepository):
    async def list_for_owner(self, owner_id: int) -> Sequence[Note]:
        return await self._all(
            select(Note).where(Note.owner_id == owner_id).order_by(Note.id.desc())
        )

    # The owner's row is locked first, so two requests that arrive together are
    # counted one after the other and the limit holds under concurrency.
    async def create_within_limit(self, note: Note, limit: int) -> Note | None:
        await self._session.execute(
            select(User.id).where(User.id == note.owner_id).with_for_update()
        )
        owned = await self._one(
            select(func.count()).select_from(Note).where(Note.owner_id == note.owner_id)
        )
        if owned >= limit:
            return None
        return await self._insert_refreshed(note)
