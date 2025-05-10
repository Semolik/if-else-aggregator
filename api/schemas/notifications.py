from datetime import datetime
import uuid
from pydantic import BaseModel


class NotificationRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    is_read: bool
    text: str

    class Config:
        from_attributes = True
