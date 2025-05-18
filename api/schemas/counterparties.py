from datetime import datetime
import uuid
from pydantic import BaseModel, field_validator, model_validator

from schemas.categories import CategoryRead
from schemas.files import File
from schemas.helpers import ValidateJsonWithFormBody
from datetime import date
from models.counterparty_models import CounterpartyType


class LegalEntityOrOrganization(BaseModel):
    kpp: str

    @field_validator("kpp")
    def validate_kpp(cls, value):
        if not value.isdigit() or len(value) != 9:
            raise ValueError("КПП должен состоять из 9 цифр")
        return value


class Passport(BaseModel):
    first_name: str
    last_name: str
    patronymic: str | None = None
    birth_date: datetime
    passport_series: str
    passport_number: str
    passport_date: datetime
    passport_code: str
    passport_address: str
    passport_issued_by: str


class CounterpartyInfoPublicBase(BaseModel):
    name: str
    actual_address: str

    class Config:
        from_attributes = True


class CounterpartyCreateFieldsShort(CounterpartyInfoPublicBase):
    inn: str
    legal_address: str
    ogrn: str
    counterparty_type: CounterpartyType
    sphere_id: uuid.UUID

    class Config:
        from_attributes = True
        exclude = {'sphere'}


class CounterpartyInfoPublic(CounterpartyInfoPublicBase):
    sphere: CategoryRead


class CounterpartyCreateFields(CounterpartyCreateFieldsShort):
    passport: Passport | None = None
    legal_entity_or_organization: LegalEntityOrOrganization | None = None

    class Config:
        from_attributes = True


class CounterpartyContactsFields(BaseModel):
    description: str
    phone: str
    email: str
    website: str
    vk: str
    telegram: str
    ok: str
    whatsapp: str

    class Config:
        from_attributes = True


class CounterpartyContactRead(CounterpartyContactsFields):
    id: uuid.UUID
    counterparty_id: uuid.UUID

    class Config:
        from_attributes = True


class CounterpartyCreate(CounterpartyCreateFields, ValidateJsonWithFormBody):

    @model_validator(mode='after')
    def validate_passport(self):
        if not self.inn.isdigit():
            raise ValueError("ИНН должен содержать только цифры")
        if not self.ogrn.isdigit():
            raise ValueError("ОГРН должен содержать только цифры")

        if self.counterparty_type == CounterpartyType.IndividualEntrepreneur:
            if not self.passport:
                raise ValueError("Для ИП необходимо указать паспортные данные")
            if self.legal_entity_or_organization:
                raise ValueError(
                    "Для ИП данные юридического лица или организации не требуются")
            if len(self.inn) != 12:
                raise ValueError(
                    "ИНН индивидуального предпринимателя должен состоять из 12 цифр")
            if len(self.ogrn) != 15:
                raise ValueError(
                    "ОГРНИП должен состоять из 15 цифр для индивидуального предпринимателя")
        if self.counterparty_type == CounterpartyType.LegalEntityAndOrganization:
            if self.passport:
                raise ValueError(
                    "Для организаций паспортные данные не требуются")
            if not self.legal_entity_or_organization:
                raise ValueError(
                    "Для организаций необходимо указать данные юридического лица или организации")
            if len(self.inn) != 10:
                raise ValueError(
                    "ИНН организации должен состоять из 10 цифр")
            if len(self.ogrn) != 13:
                raise ValueError(
                    "ОГРН должен состоять из 13 цифр для организаций")

        return self


class CounterpartyUpdate(CounterpartyCreate):
    class Config:
        exclude = {'type', 'sphere_id', 'sphere'}


class CounterpartyRequestRead(CounterpartyCreateFields):
    id: uuid.UUID
    sphere: CategoryRead
    counterparty_id: uuid.UUID
    created_at: datetime
    accepted: bool | None = None
    files: list[File]
    edit_by_user_id: uuid.UUID | None = None

    class Config:
        from_attributes = True


class CounterpartyFieldsShortAccepted(CounterpartyCreateFieldsShort):
    accepted: bool | None = None
    id: uuid.UUID
    passport: Passport | None = None
    legal_entity_or_organization: LegalEntityOrOrganization | None = None
    sphere: CategoryRead

    class Config:
        from_attributes = True


class Counterparty(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    last_accepted_request: CounterpartyFieldsShortAccepted | None = None
    last_request: CounterpartyFieldsShortAccepted
    contacts: CounterpartyContactsFields

    class Config:
        from_attributes = True


class CounterpartyInfo(BaseModel):
    id: uuid.UUID
    last_accepted_request: CounterpartyInfoPublic
    contacts: CounterpartyContactsFields
    rating: float
    reviews_count: int
    is_favorite: bool = False
    is_subscribed: bool = False

    class Config:
        from_attributes = True


class CounterpartyStats(BaseModel):
    reviews_count: int
    notifications_subscriptions_count: int
    favorites_count: int
    events_count: int
    rating: float

    class Config:
        from_attributes = True


class CounterpartyStatsDay(BaseModel):
    date: date
    events_views_count: int
    events_favorites_count: int
    notifications_subscriptions_count: int
    counterparty_favorites_count: int
    counterparty_views_count: int
    reviews_count: int

    class Config:
        from_attributes = True
