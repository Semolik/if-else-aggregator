from datetime import datetime
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Boolean, Column, DateTime, Enum, Integer, String, ForeignKey, and_, case, func, select
from sqlalchemy.orm import column_property
from sqlalchemy.orm import relationship
from models.views_models import View
from models.categories_models import Category
from db.session import Base
from geoalchemy2 import Geometry
from models.files_models import Image
import enum
from pgvector.sqlalchemy import Vector
from core.config import settings


class EventInviteStatus(enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class EventRegistrationStatus(enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


event_registration_statuses_messages = {
    EventRegistrationStatus.PENDING.value: "ожидает подтверждения",
    EventRegistrationStatus.ACCEPTED.value: "подтверждено",
    EventRegistrationStatus.REJECTED.value: "отклонено",
}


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
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)


class EventUserInterested(Base):
    __tablename__ = "events_users_interested"
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"
    ), primary_key=True)
    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id", ondelete="CASCADE"), primary_key=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    event = relationship(
        'Event', foreign_keys=[event_id], overlaps="events_users_interested")
    user = relationship(
        "User", foreign_keys=[user_id], overlaps="events_users_interested")


class EventReview(Base):
    __tablename__ = "event_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"), nullable=True)
    text = Column(String(500), nullable=False)
    rating = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)

    event = relationship(
        "Event", foreign_keys=[event_id], single_parent=True
    )
    user = relationship(
        "User", foreign_keys=[user_id]
    )


class EventRegistration(Base):
    __tablename__ = "event_registrations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey(
        "event_sessions.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=False), onupdate=func.now(), nullable=True)
    status = Column(Enum(EventRegistrationStatus), nullable=False,
                    default=EventRegistrationStatus.PENDING)
    user = relationship(
        "User", foreign_keys=[user_id]
    )
    session = relationship(
        "EventSession", foreign_keys=[session_id], single_parent=True, backref="registrations"
    )


class EventSession(Base):
    __tablename__ = "event_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id", ondelete="CASCADE"), nullable=False)
    start_date = Column(DateTime(timezone=False), nullable=False)
    end_date = Column(DateTime(timezone=False), nullable=False)
    event = relationship(
        "Event", foreign_keys=[event_id], single_parent=True
    )
    registration_closed = Column(Boolean, nullable=False, default=False)
    accepted_registrations_count = column_property(
        select(func.count(EventRegistration.id))
        .where(
            EventRegistration.session_id == id,
            EventRegistration.status == EventRegistrationStatus.ACCEPTED
        )
        .correlate_except(EventRegistration)
        .label("accepted_registrations_count")
    )

    @property
    def is_passed(self):
        return self.start_date < datetime.now()


class EventExpert(Base):
    __tablename__ = "event_experts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey(
        "events.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    position = Column(String, nullable=False, default="")
    order = Column(Integer, nullable=False, default=0)
    image_id = Column(UUID(as_uuid=True), ForeignKey(
        Image.id), nullable=True)
    image = relationship(
        Image, foreign_keys=[image_id], overlaps="event_experts", cascade="all, delete-orphan", single_parent=True)


class Event(Base):
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    counterparty_id = Column(UUID(as_uuid=True), ForeignKey(
        "counterparties.id", onupdate="CASCADE", ondelete="CASCADE"
    ), nullable=False)
    use_marking = Column(Boolean, nullable=False, server_default='false')
    counterparty = relationship(
        'Counterparty', foreign_keys=[counterparty_id])
    category_id = Column(UUID(as_uuid=True), ForeignKey(
        Category.id, onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    category = relationship(
        Category, foreign_keys=[category_id])
    start_date = Column(DateTime(timezone=False), nullable=False)
    end_date = Column(DateTime(timezone=False), nullable=False)
    online = Column(Boolean, nullable=False)
    link = Column(String, nullable=False, default="")
    coordinates = Column(Geometry('POINT'), nullable=True)
    periodic = Column(Boolean, nullable=False, default=False)
    location = Column(String, nullable=True)
    city_id = Column(UUID(as_uuid=True), ForeignKey(
        "cities.id", onupdate="CASCADE", ondelete="SET NULL"), nullable=True)
    city = relationship(
        City, foreign_keys=[city_id], overlaps="events")

    tags = relationship(
        "Tag",
        secondary="events_tags_relation",
        primaryjoin="Event.id == events_tags_relation.c.event_id",
        secondaryjoin="and_(Tag.id == events_tags_relation.c.tag_id, foreign(Tag.is_active) == True)"
    )
    preview_image_id = Column(UUID(as_uuid=True), ForeignKey(
        Image.id), nullable=False)
    preview_image = relationship(
        Image, foreign_keys=[preview_image_id])
    detail_image_id = Column(UUID(as_uuid=True), ForeignKey(
        Image.id), nullable=True)
    detail_image = relationship(
        Image, foreign_keys=[detail_image_id])
    experts = relationship(
        EventExpert, backref="event", cascade="all, delete-orphan", single_parent=True, order_by="EventExpert.order")
    order = Column(Integer, nullable=False, default=0, server_default="0")
    tag_vector = Column(Vector(settings.MAX_TAGS))
    reviews_count = column_property(
        select(func.count(EventReview.id)).where(
            EventReview.event_id == id).correlate_except(EventReview).label("reviews_count")
    )
    users_count = column_property(
        select(func.count(EventRegistration.user_id))
        .join(EventSession, EventSession.id == EventRegistration.session_id)
        .where(
            and_(
                EventSession.event_id == id,
                EventRegistration.status == EventRegistrationStatus.ACCEPTED,
                case(
                    (end_date < datetime.now(),
                        EventSession.start_date < datetime.now()),
                    else_=True)
            )
        )
        .correlate_except(EventRegistration)
        .label("users_count")
    )
    interested_users_count = column_property(
        select(func.count(EventUserInterested.user_id)).where(
            EventUserInterested.event_id == id).correlate_except(EventUserInterested).label("interested_users_count")
    )

    rating = column_property(
        select(func.round(func.coalesce(func.avg(EventReview.rating), 0), 2)).where(
            EventReview.event_id == id).correlate_except(EventReview).label("rating")
    )
    reviews_count = column_property(
        select(func.count(EventReview.id)).where(
            EventReview.event_id == id).correlate_except(EventReview).scalar_subquery().label("reviews_count")
    )
    has_sessions = column_property(
        select(func.count(EventSession.id) > 0).where(
            EventSession.event_id == id).correlate_except(EventSession).label("has_sessions")
    )
    has_passed_sessions = column_property(
        select(func.count(EventSession.id) > 0).where(
            EventSession.event_id == id,
            EventSession.start_date < datetime.now()
        ).correlate_except(EventSession).label("has_passed_sessions")
    )
    is_passed = column_property(
        case(
            (periodic == True,
             select(func.count(EventSession.id) == 0).where(
                 EventSession.event_id == id,
                 EventSession.start_date > func.now()
             ).correlate_except(EventSession).scalar_subquery()),
            else_=start_date < func.now()
        )
    )

    views_count = column_property(
        select(func.count(View.id)).where(
            View.entity_id == id,
            View.entity_type == "event").correlate_except(View).scalar_subquery().label("viewes_count")
    )


class EventInvitation(Base):
    __tablename__ = "event_invitations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey(
        "event_sessions.id", ondelete="CASCADE"), nullable=False)
    from_user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"), nullable=True)
    to_user_id = Column(UUID(as_uuid=True), ForeignKey(
        "users.id", ondelete="CASCADE"), nullable=True)
    status = Column(Enum(EventInviteStatus), nullable=False,
                    default=EventInviteStatus.PENDING)
    created_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=False),
                        server_default=func.now(), nullable=False)
    viewed = Column(Boolean, default=False, nullable=False)

    session = relationship(
        "EventSession", foreign_keys=[session_id], single_parent=True
    )
    from_user = relationship(
        "User", foreign_keys=[from_user_id]
    )
    to_user = relationship(
        "User", foreign_keys=[to_user_id]
    )
