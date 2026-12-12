from fastapi import status

from app.api.deps import CurrentUser, NoteServiceDep
from app.api.v1.routing import protected_router
from app.schemas.note import NoteCreate, NoteRead

private_router = protected_router(prefix="/notes", tags=["notes"])


@private_router.get("")
async def list_notes(
    current_user: CurrentUser, service: NoteServiceDep
) -> list[NoteRead]:
    notes = await service.list_for_owner(current_user.id)
    return [NoteRead.model_validate(note) for note in notes]


@private_router.post("", status_code=status.HTTP_201_CREATED)
async def create_note(
    data: NoteCreate, current_user: CurrentUser, service: NoteServiceDep
) -> NoteRead:
    note = await service.create(current_user.id, data)
    return NoteRead.model_validate(note)
