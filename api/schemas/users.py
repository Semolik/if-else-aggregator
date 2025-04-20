from datetime import date, datetime
from typing import Any, Dict, Optional, Type, TypeVar
import uuid
from pydantic import BaseModel, EmailStr
from schemas.files import ImageLink
from schemas.events import EventReadShort
from models.user_models import UserRole


class BaseUserFields(BaseModel):
    role: UserRole
    name: str


class UserCreate(BaseUserFields):
    email: EmailStr
    password: str

    def create_update_dict(self):
        return self.model_dump(
            exclude_unset=True,
            exclude={
                "id",
                "oauth_accounts",

            },
        )

    def create_update_dict_superuser(self):
        return self.model_dump(exclude_unset=True, exclude={"id"})


class UserUpdate(UserCreate):
    password: Optional[str] = None
    events_private: bool
    phone: str


class UserReadShort(BaseUserFields):
    id: uuid.UUID
    image: ImageLink | None = None
    events_private: bool

    class Config:
        from_attributes = True


class EventUser(UserReadShort):
    email: EmailStr
    phone: str

    class Config:
        from_attributes = True


class UserRead(EventUser):

    class Config:
        from_attributes = True


class FriendStatusResponse(BaseModel):
    request_sent: bool
    request_accepted: bool
    request_sent_by_me: bool


class FriendUser(UserReadShort):
    status: FriendStatusResponse

    class Config:
        from_attributes = True


class FriendUserModerator(FriendUser, UserRead):
    events_private: bool
    role: UserRole

    class Config:
        from_attributes = True
