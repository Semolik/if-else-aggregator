from datetime import date, datetime
from typing import Any, Dict, Optional, Type, TypeVar
import uuid
from pydantic import BaseModel, EmailStr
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


class UserUpdate(UserCreate):
    password: Optional[str] = None


class UserRead(BaseUserFields):
    id: uuid.UUID
    email: EmailStr
    name: str

    class Config:
        from_attributes = True
        exclude = {'password'}


class UserReadShort(UserRead):
    class Config:
        from_attributes = True
        exclude = {'password', 'role', 'email'}


class FriendStatusResponse(BaseModel):
    request_sent: bool
    request_accepted: bool
