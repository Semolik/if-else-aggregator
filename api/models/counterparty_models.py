import enum
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, Date, String, DateTime, func, Enum, Boolean, ForeignKey, select
from sqlalchemy.orm import relationship, column_property
from models.events_models import Event, EventReview
from models.files_models import File
from models.categories_models import Category
from db.session import Base


class CounterpartyType(enum.Enum):
    # Юридическое лицо и организация
    LegalEntityAndOrganization = 'LegalEntityAndOrganization'
    # Индивидуальный предприниматель
    IndividualEntrepreneur = 'IndividualEntrepreneur'


class CounterpartyRequest(Base):
    __tablename__ = "counterparties_requests"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    counterparty_id = Column(UUID(as_uuid=True), ForeignKey(
        'counterparties.id', ondelete="CASCADE"), nullable=True)
    name = Column(String, nullable=False)
    inn = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    counterparty_type = Column(Enum(CounterpartyType), nullable=False)
    legal_address = Column(String, nullable=False)
    actual_address = Column(String, nullable=True)
    ogrn = Column(String, nullable=False)  # ОГРН и ОГРНИП
    accepted = Column(Boolean, nullable=True)
    passport_id = Column(UUID(as_uuid=True), ForeignKey(
        "passports.id", ondelete="SET NULL"), nullable=True)
    legal_entity_or_organization_id = Column(UUID(as_uuid=True), ForeignKey(
        "legal_entities_and_organizations.id", ondelete="SET NULL"), nullable=True)
    edit_by_user_id = Column(UUID(as_uuid=True), ForeignKey(
        'users.id', ondelete="SET NULL"), nullable=True)
    files = relationship("File", secondary="counterparty_files_relation",
                         backref="counterparty_files_relation", cascade="all, delete-orphan", single_parent=True)
    passport = relationship("Passport", foreign_keys=[
                            passport_id], cascade="all, delete-orphan", single_parent=True)
    legal_entity_or_organization = relationship(
        "LegalEntityAndOrganization", foreign_keys=[legal_entity_or_organization_id], cascade="all, delete-orphan", single_parent=True)
    counterparty = relationship(
        "Counterparty", foreign_keys=[counterparty_id], cascade="all, delete-orphan", single_parent=True)
    sphere_id = Column(UUID(as_uuid=True), ForeignKey(
        'categories.id', ondelete="CASCADE"), nullable=False)
    sphere = relationship(
        Category, foreign_keys=[sphere_id], overlaps="events")


class Counterparty(Base):
    __tablename__ = "counterparties"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        'users.id'), nullable=False)
    user = relationship(
        "User", foreign_keys=[user_id])

    last_accepted_request = relationship(
        "CounterpartyRequest",
        primaryjoin="and_(CounterpartyRequest.counterparty_id == Counterparty.id, CounterpartyRequest.accepted == True)",
        order_by="CounterpartyRequest.created_at.desc()",
        uselist=False,
        viewonly=True,
        post_update=True,
        cascade="all, delete-orphan",
        single_parent=True
    )
    last_request = relationship(
        "CounterpartyRequest",
        primaryjoin="CounterpartyRequest.counterparty_id == Counterparty.id",
        order_by="CounterpartyRequest.created_at.desc()",
        uselist=False,
        viewonly=True,
        post_update=True,
        cascade="all, delete-orphan",
        single_parent=True
    )

    contacts = relationship(
        "CounterpartyContacts",
        backref="counterparty",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False
    )
    reviews_count = column_property(
        select(func.count(EventReview.id))
        .join(Event, Event.id == EventReview.event_id)
        .where(Event.counterparty_id == id)
        .correlate_except(EventReview)
        .label("reviews_count")
    )

    rating = column_property(
        select(func.round(func.coalesce(func.avg(EventReview.rating), 0), 2))
        .join(Event, Event.id == EventReview.event_id)
        .where(Event.counterparty_id == id)
        .correlate_except(EventReview)
        .label("rating")
    )


class CounterpartyContacts(Base):
    __tablename__ = "counterparty_contacts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    counterparty_id = Column(
        UUID(as_uuid=True),
        ForeignKey("counterparties.id", ondelete="CASCADE"),
        nullable=False
    )
    phone = Column(String, nullable=False)
    email = Column(String, nullable=False)
    whatsapp = Column(String, nullable=False, default="")
    website = Column(String, nullable=False, default="")
    vk = Column(String, nullable=False, default="")
    telegram = Column(String, nullable=False, default="")
    ok = Column(String, nullable=False, default="")
    description = Column(String, nullable=False, default="")


class CounterpartyFavoritesRelation(Base):
    __tablename__ = "counterparties_favorites_relation"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        'users.id', ondelete="CASCADE"), nullable=False)
    counterparty_id = Column(UUID(as_uuid=True), ForeignKey(
        Counterparty.id, ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    user = relationship(
        "User", foreign_keys=[user_id])
    counterparty = relationship(
        "Counterparty", foreign_keys=[counterparty_id])


class CounterpartyFilesRelation(Base):
    __tablename__ = "counterparty_files_relation"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    counterparty_request_id = Column(UUID(as_uuid=True), ForeignKey(
        CounterpartyRequest.id, ondelete="CASCADE"), nullable=False)
    file_id = Column(UUID(as_uuid=True),
                     ForeignKey(File.id, ondelete="CASCADE"), nullable=False)


class LegalEntityAndOrganization(Base):
    __tablename__ = "legal_entities_and_organizations"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    kpp = Column(String, nullable=False)


class Passport(Base):
    __tablename__ = "passports"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String, nullable=False)  # Имя
    last_name = Column(String, nullable=False)  # Фамилия
    patronymic = Column(String, nullable=True)  # Отчество
    birth_date = Column(Date, nullable=False)  # Дата рождения
    passport_series = Column(String, nullable=False)  # Серия паспорта
    passport_number = Column(String, nullable=False)  # Номер паспорта
    passport_date = Column(Date, nullable=False)  # Дата выдачи паспорта
    passport_code = Column(String, nullable=False)  # Код подразделения
    passport_address = Column(String, nullable=False)  # Адрес регистрации
    passport_issued_by = Column(String, nullable=False)  # Кем выдан паспорт


class CounterpartyNotificationSubscription(Base):
    __tablename__ = "counterparty_notification_subscriptions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey(
        'users.id', ondelete="CASCADE"), nullable=False)
    counterparty_id = Column(UUID(as_uuid=True), ForeignKey(
        Counterparty.id, ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    user = relationship(
        "User", foreign_keys=[user_id])
    counterparty = relationship(
        "Counterparty", foreign_keys=[counterparty_id])
