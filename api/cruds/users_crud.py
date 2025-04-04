import uuid
from sqlalchemy import select
from cruds.base_crud import BaseCRUD
from models.user_models import User
from schemas.users import UserUpdate
from core.users_controller import get_user_manager_context
from models.user_models import UserRole, User
from models.counterparty_models import Counterparty


class UsersCRUD(BaseCRUD):
    async def get_user_by_id(self, user_id: uuid.UUID) -> User:
        query = await self.db.execute(select(User).where(User.id == user_id))
        return query.scalars().first()

    async def get_user_by_email(self, email: str) -> User:
        user = select(User).where(User.email == email)
        result = await self.db.execute(user)
        return result.scalars().first()

    async def update_user_role(self, user: User, role: UserRole) -> User:
        user.role = role
        user = await self.update(user)
        return user

    async def update_user(self, user: User, user_data: UserUpdate, update_as_moderator: bool = False) -> User:
        if update_as_moderator:
            user.role = user_data.role
        user.name = user_data.name
        user.email = user_data.email
        if user_data.password:
            async with get_user_manager_context(self.db) as user_manager:
                user.hashed_password = user_manager.password_helper.hash(
                    user_data.password)
        user = await self.update(user)

        return user

    async def has_admin(self) -> bool:
        query = await self.db.execute(select(User).where(User.role == UserRole.ADMIN))
        return query.scalar() is not None

    async def user_has_accepted_counterparty(self, user: User) -> bool:
        query = await self.db.execute(
            select(Counterparty).where(Counterparty.user_id == user.id, Counterparty.accepted == True))
        return query.scalar() is not None

    async def user_has_counterparty(self, user: User) -> bool:
        query = await self.db.execute(
            select(Counterparty).where(Counterparty.user_id == user.id))
        return query.scalar() is not None
