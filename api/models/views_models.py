from datetime import datetime
import enum
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, String, DateTime, func, ForeignKey

from db.session import Base


class View(Base):
    __tablename__ = "views"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    entity_type = Column(String, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"), nullable=True)
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)
    user_agent = Column(String, nullable=False)
    ip_address = Column(String, nullable=False)
