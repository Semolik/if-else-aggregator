from datetime import datetime
import enum
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, Date, String, DateTime, func, Enum, Boolean, ForeignKey
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
from models.files_models import Image
from db.session import Base
from sqlalchemy.orm import relationship


class UserRole(enum.Enum):
    USER = "user"
    ORGANIZER = "organizer"
    MODERATOR = "moderator"
    ADMIN = "admin"


def is_role_compatible(user_role: UserRole, required_role: UserRole) -> bool:
    # Иерархия ролей (меньший номер = меньшие права)
    role_hierarchy = {
        UserRole.USER: 1,
        UserRole.ORGANIZER: 2,
        UserRole.MODERATOR: 3,
        UserRole.ADMIN: 4,
    }
    return role_hierarchy.get(user_role, 0) >= role_hierarchy.get(required_role, 0)


class User(SQLAlchemyBaseUserTableUUID, Base):
    __tablename__ = "users"
    # убираем лишние поля, так как идет другая логика работы с ролями пользователей
    is_superuser = None
    is_active = True
    is_verified = None

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(),
                        onupdate=func.now(), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    events_private = Column(Boolean, default=False, nullable=False)
    image_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            Image.id, ondelete="SET NULL"),
        nullable=True,
    )
    image = relationship(
        Image,
        foreign_keys=[image_id],
        cascade="all,delete",
    )

    def role_equal_or_higher(self, required_role: UserRole) -> bool:
        return is_role_compatible(self.role, required_role)

        # Models for user relationships (favorites and friends)


class FriendRelation(Base):
    __tablename__ = "friends_users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=False)
    friend_user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=False)
    accepted = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime, server_default=func.now(),
                        onupdate=func.now(), nullable=False)
