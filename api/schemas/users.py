from typing import Optional
import uuid
from pydantic import BaseModel, EmailStr
from models.events_models import EventRegistrationStatus
from schemas.files import ImageLink
from models.user_models import UserRole


class BaseUserFields(BaseModel):
    name: str
    role: UserRole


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


class UserCreateNullableEmail(UserCreate):
    email: EmailStr | None = None


class UserCreateSuperuser(UserCreate):
    is_verified: bool = False


class UserUpdate(UserCreate):
    password: Optional[str] = None
    events_private: bool
    phone: str
    use_2fa: bool


class UserReadShort(BaseUserFields):
    id: uuid.UUID
    image: ImageLink | None = None
    events_private: bool

    class Config:
        from_attributes = True


class UserReadShortRegistration(UserReadShort):
    is_registered: bool
    invitation_id: uuid.UUID | None


class EventUser(UserReadShort):
    email: EmailStr | None
    phone: str

    class Config:
        from_attributes = True


class UserRead(EventUser):
    is_verified: bool
    use_2fa: bool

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
