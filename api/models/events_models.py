from operator import or_
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Boolean, Column, DateTime, String, ForeignKey, and_, func, Float, select
from sqlalchemy.orm import relationship
from schemas.events import InterestedStatus
from db.session import Base
from geoalchemy2 import Geometry
from models.counterparty_models import Counterparty
from models.tags_models import Tag
from models.files_models import Image
from sqlalchemy.orm import object_session
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.sql import bindparam
from models.user_models import FriendRelation, User


class City(Base):
    __tablename__ = "cities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    coordinates = Column(Geometry('POINT'), nullable=True)


class Event(Base):
    __tablename__ = "events"
    current_user_id = None

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    counterparty_id = Column(UUID(as_uuid=True), ForeignKey(
        "counterparties.id", onupdate="CASCADE", ondelete="CASCADE"
    ), nullable=False)
    counterparty = relationship(
        Counterparty, foreign_keys=[counterparty_id])
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    online = Column(Boolean, nullable=False)
    location = Column(String, nullable=False)
    coordinates = Column(Geometry('POINT'), nullable=True)
    city_id = Column(UUID(as_uuid=True), ForeignKey(
        "cities.id", onupdate="CASCADE", ondelete="SET NULL"), nullable=True)
    city = relationship(
        City, foreign_keys=[city_id], overlaps="events")
    tags = relationship(
        Tag, secondary="events_tags_relation")
    preview_image_id = Column(UUID(as_uuid=True), ForeignKey(
        Image.id), nullable=False)
    preview_image = relationship(
        Image, foreign_keys=[preview_image_id])
    detail_image_id = Column(UUID(as_uuid=True), ForeignKey(
        Image.id), nullable=True)
    detail_image = relationship(
        Image, foreign_keys=[detail_image_id])


class EventTagRelation(Base):
    __tablename__ = "events_tags_relation"

    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id",  ondelete="CASCADE"
    ), primary_key=True)
    event = relationship(
        Event, foreign_keys=[event_id], overlaps="events_tags_relation,tags", cascade="all, delete-orphan", single_parent=True)
    tag_id = Column(UUID(as_uuid=True), ForeignKey(
        "tags.id",  ondelete="CASCADE"), primary_key=True)
    tag = relationship(
        Tag, foreign_keys=[tag_id], overlaps="events_tags_relation,tags", cascade="all, delete-orphan", single_parent=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)


class EventUserInterested(Base):
    __tablename__ = "events_users_interested"
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"
    ), primary_key=True)
    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id", ondelete="CASCADE"), primary_key=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    visited = Column(Boolean, default=False, nullable=False)
    event = relationship(
        Event, foreign_keys=[event_id], overlaps="events_users_interested")
    user = relationship(
        "User", foreign_keys=[user_id], overlaps="events_users_interested")
