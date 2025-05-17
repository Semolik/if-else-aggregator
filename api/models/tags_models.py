import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Boolean, Column, DateTime, String, ForeignKey, func, select
from sqlalchemy.orm import relationship, aliased, column_property
from db.session import Base
from models.events_models import EventTagRelation


class FavoriteTagRelation(Base):
    __tablename__ = "favorite_tags_relation"

    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"), primary_key=True)
    tag_id = Column(UUID(as_uuid=True), ForeignKey(
        "tags.id", ondelete="CASCADE"), primary_key=True)
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)
    tag = relationship("Tag",
                       foreign_keys=[tag_id], single_parent=True)
    user = relationship("User",
                        foreign_keys=[user_id], single_parent=True)


class Tag(Base):
    __tablename__ = "tags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True)
    events_count = column_property(
        select(func.count(EventTagRelation.event_id)).where(
            EventTagRelation.tag_id == id).correlate_except(EventTagRelation).scalar_subquery()
    )
    likes_count = column_property(
        select(func.count(FavoriteTagRelation.user_id)).where(
            FavoriteTagRelation.tag_id == id).correlate_except(FavoriteTagRelation).scalar_subquery()
    )
    is_active = Column(Boolean, default=True, server_default="true")
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)
