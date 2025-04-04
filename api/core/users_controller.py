
from fastapi_users.authentication import CookieTransport
from core.authenticator import CustomAuthenticator
from schemas.users import UserCreate
import uuid
from typing import Optional
import contextlib
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, FastAPIUsers, UUIDIDMixin
from fastapi_users.authentication import (
    AuthenticationBackend,
    JWTStrategy,
)
from fastapi_users.exceptions import UserAlreadyExists
from fastapi_users.db import SQLAlchemyUserDatabase
from models.user_models import User, UserRole

from db.session import get_async_session, AsyncSession, get_async_session_context
from core.config import settings


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, User)


class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    reset_password_token_secret = settings.SECRET
    verification_token_secret = settings.SECRET

    async def on_after_register(self, user: User, request: Optional[Request] = None):
        print(f"User {user.email} has registered.")


async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield UserManager(user_db)


cookie_transport = CookieTransport(cookie_max_age=3600)


def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=settings.SECRET, lifetime_seconds=3600)


auth_backend = AuthenticationBackend(
    name="jwt",
    transport=cookie_transport,
    get_strategy=get_jwt_strategy,
)


class CustomFastAPIUsers(FastAPIUsers[User, uuid.UUID]):
    def __init__(
        self,
    ):
        self.authenticator = CustomAuthenticator(
            [auth_backend], get_user_manager)
        self.get_user_manager = get_user_manager
        self.current_user = self.authenticator.current_user


fastapi_users = CustomFastAPIUsers()

current_organizer = fastapi_users.current_user(organizer=True)
current_moderator = fastapi_users.current_user(moderator=True)
current_admin = fastapi_users.current_user(admin=True)
optional_current_user = fastapi_users.current_user(optional=True)
current_user = fastapi_users.current_user()
get_user_db_context = contextlib.asynccontextmanager(get_user_db)
get_user_manager_context = contextlib.asynccontextmanager(get_user_manager)


async def create_user(email: str, password: str, name: str, role: UserRole = UserRole.USER):
    try:
        async with get_async_session_context() as session:
            async with get_user_db_context(session) as user_db:
                async with get_user_manager_context(user_db) as user_manager:
                    db_user = await user_manager.create(
                        UserCreate(
                            email=email,
                            password=password,
                            name=name,
                            role=role,
                        )
                    )
                    return db_user
    except UserAlreadyExists:
        print(f"User {email} already exists")


async def get_user_by_id(id: uuid.UUID):
    async with get_async_session_context() as session:
        async with get_user_db_context(session) as user_db:
            async with get_user_manager_context(user_db) as user_manager:
                return await user_manager.get(id)
