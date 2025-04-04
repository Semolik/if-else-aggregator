import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, DateTime, String, ForeignKey, func
from sqlalchemy.orm import relationship
from db.session import Base


class Tag(Base):
    __tablename__ = "tags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True)


class FavoriteTagRelation(Base):
    __tablename__ = "favorite_tags_relation"

    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id"), primary_key=True)
    tag_id = Column(UUID(as_uuid=True), ForeignKey(
        "tags.id"), primary_key=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
