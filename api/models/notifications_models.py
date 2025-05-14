import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Boolean, Column, DateTime, String, ForeignKey, func
from sqlalchemy.orm import relationship
from db.session import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    user = relationship("User",
                        foreign_keys=[user_id], cascade="all, delete-orphan", single_parent=True)
    text = Column(String, nullable=False)
