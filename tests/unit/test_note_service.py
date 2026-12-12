import pytest

from app.core.constants import MAX_NOTES_PER_OWNER
from app.core.error_codes import ErrorCode
from app.core.exceptions import ConflictError
from app.schemas.note import NoteCreate
from app.services.note_service import NoteService
from tests.unit.fakes import FakeNoteRepository

OWNER_ID = 1
OTHER_OWNER_ID = 2


async def test_create_stores_the_note_for_its_owner() -> None:
    service = NoteService(FakeNoteRepository())

    note = await service.create(OWNER_ID, NoteCreate(text="remember"))

    assert (note.owner_id, note.text) == (OWNER_ID, "remember")


async def test_list_is_newest_first_and_only_the_owners() -> None:
    service = NoteService(FakeNoteRepository())
    await service.create(OWNER_ID, NoteCreate(text="older"))
    await service.create(OTHER_OWNER_ID, NoteCreate(text="not mine"))
    await service.create(OWNER_ID, NoteCreate(text="newer"))

    notes = await service.list_for_owner(OWNER_ID)

    assert [note.text for note in notes] == ["newer", "older"]


async def test_create_refuses_a_note_past_the_limit() -> None:
    service = NoteService(FakeNoteRepository())
    for index in range(MAX_NOTES_PER_OWNER):
        await service.create(OWNER_ID, NoteCreate(text=f"note {index}"))

    with pytest.raises(ConflictError) as refused:
        await service.create(OWNER_ID, NoteCreate(text="one too many"))

    assert refused.value.code == ErrorCode.NOTE_LIMIT_REACHED
    assert refused.value.params == {"limit": MAX_NOTES_PER_OWNER}


async def test_the_limit_is_counted_per_owner() -> None:
    service = NoteService(FakeNoteRepository())
    for index in range(MAX_NOTES_PER_OWNER):
        await service.create(OWNER_ID, NoteCreate(text=f"note {index}"))

    note = await service.create(OTHER_OWNER_ID, NoteCreate(text="mine"))

    assert note.owner_id == OTHER_OWNER_ID
