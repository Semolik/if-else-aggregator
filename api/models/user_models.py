from datetime import datetime
import enum
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, Date, Integer, String, DateTime, and_, exists, func, Enum, Boolean, ForeignKey, select
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
from models.counterparty_models import CounterpartyRequest, Counterparty
from models.files_models import Image
from db.session import Base
from sqlalchemy.orm import relationship, column_property
from sqlalchemy.orm import Mapped, mapped_column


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
    email = Column(String, nullable=True)
    use_2fa = Column(Boolean, default=False, nullable=False)
    hashed_password: Mapped[str] = mapped_column(
        String(length=1024), nullable=True
    )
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
    phone = Column(String, nullable=False, default="")

    def role_equal_or_higher(self, required_role: UserRole) -> bool:
        return is_role_compatible(self.role, required_role)


class MFACode(Base):
    __tablename__ = "mfa_codes"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=False)
    code = Column(Integer, nullable=False)
    expires_at = Column(DateTime, nullable=False)


class VkOauthAccount(Base):
    __tablename__ = "vk_oauth_accounts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=False)
    vk_user_id = Column(Integer, nullable=False)
    сreated_at = Column(DateTime, server_default=func.now(), nullable=False)


class FriendRelation(Base):
    __tablename__ = "friends_users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=False)
    friend_user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=False)
    accepted = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime(timezone=False), server_default=func.now(),
                        onupdate=func.now(), nullable=False)


class FailedLoginAttempt(Base):
    __tablename__ = "failed_login_attempts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=True)
    ip_address = Column(String, nullable=False)
    user_agent = Column(String, nullable=False)
    timestamp = Column(DateTime, server_default=func.now(), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    active = Column(Boolean, default=True,
                    nullable=False, server_default="true")


class FingerprintBlock(Base):
    __tablename__ = "fingerprint_blocks"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ip_address = Column(String, nullable=False)
    user_agent = Column(String, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    expiration_date = Column(DateTime, nullable=False)
    active = Column(Boolean, default=True, nullable=False,
                    server_default="true")


class LoginBlock(Base):
    __tablename__ = "login_blocks"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        User.id, ondelete="CASCADE"), nullable=True)
    duration_minutes = Column(Integer, nullable=False)
    expiration_date = Column(DateTime, nullable=False)
    active = Column(Boolean, default=True, nullable=False,
                    server_default="true")
