from collections.abc import Sequence

from app.core.constants import MAX_NOTES_PER_OWNER
from app.core.error_codes import ErrorCode
from app.core.exceptions import ConflictError
from app.models.note import Note
from app.schemas.note import NoteCreate
from app.services.protocols import NoteRepositoryProtocol

LIMIT_REACHED = "You have reached the limit of notes"


class NoteService:
    def __init__(self, repo: NoteRepositoryProtocol) -> None:
        self._repo = repo

    async def list_for_owner(self, owner_id: int) -> Sequence[Note]:
        return await self._repo.list_for_owner(owner_id)

    async def create(self, owner_id: int, data: NoteCreate) -> Note:
        stored = await self._repo.create_within_limit(
            Note(text=data.text, owner_id=owner_id), MAX_NOTES_PER_OWNER
        )
        if stored is None:
            raise ConflictError(
                LIMIT_REACHED,
                code=ErrorCode.NOTE_LIMIT_REACHED,
                params={"limit": MAX_NOTES_PER_OWNER},
            )
        return stored
