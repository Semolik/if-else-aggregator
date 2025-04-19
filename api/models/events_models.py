from datetime import datetime
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Boolean, Column, DateTime, Enum, String, ForeignKey, func, select
from sqlalchemy.orm import column_property
from sqlalchemy.orm import relationship, aliased
from models.categories_models import Category
from db.session import Base
from geoalchemy2 import Geometry
from models.counterparty_models import Counterparty
from models.files_models import Image
import enum


class EventInviteStatus(enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class City(Base):
    __tablename__ = "cities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    coordinates = Column(Geometry('POINT'), nullable=True)


class EventTagRelation(Base):
    __tablename__ = "events_tags_relation"

    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id",  ondelete="CASCADE"
    ), primary_key=True)
    event = relationship(
        'Event', foreign_keys=[event_id], overlaps="events_tags_relation,tags", cascade="all, delete-orphan", single_parent=True)
    tag_id = Column(UUID(as_uuid=True), ForeignKey(
        "tags.id",  ondelete="CASCADE"), primary_key=True)
    tag = relationship(
        "Tag", foreign_keys=[tag_id], overlaps="events_tags_relation,tags", cascade="all, delete-orphan", single_parent=True)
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
        'Event', foreign_keys=[event_id], overlaps="events_users_interested")
    user = relationship(
        "User", foreign_keys=[user_id], overlaps="events_users_interested")
    viewed = Column(Boolean, default=False, nullable=False)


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
    category_id = Column(UUID(as_uuid=True), ForeignKey(
        Category.id, onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    category = relationship(
        Category, foreign_keys=[category_id])
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    online = Column(Boolean, nullable=False)
    link = Column(String, nullable=False, default="")
    coordinates = Column(Geometry('POINT'), nullable=True)
    location = Column(String, nullable=True)
    city_id = Column(UUID(as_uuid=True), ForeignKey(
        "cities.id", onupdate="CASCADE", ondelete="SET NULL"), nullable=True)
    city = relationship(
        City, foreign_keys=[city_id], overlaps="events")
    tags = relationship(
        "Tag", secondary="events_tags_relation")
    preview_image_id = Column(UUID(as_uuid=True), ForeignKey(
        Image.id), nullable=False)
    preview_image = relationship(
        Image, foreign_keys=[preview_image_id])
    detail_image_id = Column(UUID(as_uuid=True), ForeignKey(
        Image.id), nullable=True)
    detail_image = relationship(
        Image, foreign_keys=[detail_image_id])
    users_count = column_property(
        select(func.count(EventUserInterested.user_id)).where(
            EventUserInterested.event_id == id).correlate_except(EventUserInterested).label("users_count")
    )

    new_users_count = column_property(
        select(func.count(EventUserInterested.user_id)).where(
            EventUserInterested.event_id == id, EventUserInterested.viewed == False).correlate_except(EventUserInterested).label("new_users_count")
    )
    users_count = column_property(
        select(func.count(EventUserInterested.user_id)).where(
            EventUserInterested.event_id == id).correlate_except(EventUserInterested).label("users_count")
    )

    @property
    def is_passed(self):
        return self.start_date < datetime.now()


class EventInvitation(Base):
    __tablename__ = "event_invitations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id", ondelete="CASCADE"), nullable=False)
    from_user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="SET NULL"), nullable=True)
    to_user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="SET NULL"), nullable=True)
    status = Column(Enum(EventInviteStatus), nullable=False,
                    default=EventInviteStatus.PENDING)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), nullable=False)
    viewed = Column(Boolean, default=False, nullable=False)

    event = relationship(
        Event, foreign_keys=[event_id], single_parent=True
    )
    from_user = relationship(
        "User", foreign_keys=[from_user_id]
    )
    to_user = relationship(
        "User", foreign_keys=[to_user_id]
    )
