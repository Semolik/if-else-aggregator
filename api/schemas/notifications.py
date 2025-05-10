import uuid
from pydantic import BaseModel


class NotificationRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: str
    is_read: str
    text: str
