from datetime import datetime

from pydantic import BaseModel, Field

from app.core.constants import NOTE_TEXT_MAX_LENGTH
from app.schemas.base import ORMModel


class NoteCreate(BaseModel):
    text: str = Field(min_length=1, max_length=NOTE_TEXT_MAX_LENGTH)


class NoteRead(ORMModel):
    id: int
    owner_id: int
    text: str
    created_at: datetime
