
from datetime import datetime
import uuid
from pydantic import BaseModel
from models.events_models import EventInviteStatus
from schemas.events import EventSessionReadFull
from schemas.users import UserReadShort


class EventInvitationRead(BaseModel):
    id: uuid.UUID
    from_user: UserReadShort
    to_user: UserReadShort
    session: EventSessionReadFull
    created_at: datetime
    updated_at: datetime
    status: EventInviteStatus

    class Config:
        from_attributes = True
