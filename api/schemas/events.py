from datetime import datetime, date
from typing import List, Optional
import uuid
from geoalchemy2 import WKBElement, WKTElement
from pydantic import BaseModel, Field, model_validator
from models.events_models import EventRegistrationStatus
from schemas.users import EventUser, UserRead, UserReadShort
from schemas.geo import Coordinates
from schemas.categories import CategoryRead
from schemas.counterparties import CounterpartyInfo
from schemas.files import ImageLink
from schemas.tags import TagRead
from pydantic import field_validator
from geoalchemy2.shape import to_shape


class EventBase(BaseModel):
    link: str
    name: str
    description: str
    start_date: datetime = Field(default_factory=datetime.now)
    end_date: datetime = Field(default_factory=datetime.now)
    online: bool
    location: str
    city_id: Optional[uuid.UUID] = None
    category_id: uuid.UUID
    order: int = 0
    use_marking: bool

    @field_validator('start_date', 'end_date')
    def remove_timezone(cls, value):
        """Удаление timezone из datetime"""
        if value.tzinfo is not None:
            return value.replace(tzinfo=None)
        return value

    @field_validator('end_date')
    def end_date_must_be_after_start_date(cls, value, info):
        """Проверка, что дата окончания после даты начала"""
        if 'start_date' in info.data:
            start_date = info.data['start_date']
            # Ensure both dates have the same timezone information
            if value.tzinfo is not None and start_date.tzinfo is None:
                start_date = start_date.replace(tzinfo=value.tzinfo)
            elif value.tzinfo is None and start_date.tzinfo is not None:
                value = value.replace(tzinfo=start_date.tzinfo)

            if value <= start_date:
                raise ValueError(
                    'Дата окончания должна быть позже даты начала')
        return value


class EventUpdate(EventBase):
    tags: List[str]
    periodic: bool
    latitude: float | None = Field(None, ge=-90, le=90)
    longitude: float | None = Field(None, ge=-180, le=180)

    @model_validator(mode='after')
    def check_coordinates_or_city_id(cls, values):
        coordinates = values.latitude is not None and values.longitude is not None
        city_id = values.city_id is not None

        if not coordinates and not city_id:
            raise ValueError(
                'Необходимо указать либо координаты (latitude, longitude), либо city_id')

        return values


class EventCreate(EventUpdate):
    ...


class CityRead(BaseModel):
    id: uuid.UUID
    name: str
    coordinates: Coordinates

    @model_validator(mode='before')
    def validate_and_transform(cls, data):
        if hasattr(data, "__dict__") and hasattr(data, "__table__"):
            if hasattr(data, "coordinates") and data.coordinates and (isinstance(data.coordinates, WKBElement) or isinstance(data.coordinates, WKTElement)):
                point = to_shape(data.coordinates)
                data.coordinates = Coordinates(
                    latitude=point.y,
                    longitude=point.x
                )
        return data

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True
        json_encoders = {
            uuid.UUID: lambda v: str(v),
        }


class InterestedStatus(BaseModel):
    interested: bool


class EventReadShort(EventBase):
    id: uuid.UUID
    tags: List[TagRead]
    periodic: bool
    preview_image: ImageLink
    coordinates: Optional[Coordinates] = None
    city: CityRead | None = None
    interested_status: InterestedStatus | None = None
    category: CategoryRead
    reviews_count: int

    @model_validator(mode='before')
    def validate_and_transform(cls, data):
        if hasattr(data, "__dict__") and hasattr(data, "__table__"):
            if hasattr(data, "coordinates") and data.coordinates and (isinstance(data.coordinates, WKBElement) or isinstance(data.coordinates, WKTElement)):
                point = to_shape(data.coordinates)
                data.coordinates = Coordinates(
                    latitude=point.y,
                    longitude=point.x
                )
        return data

    class Config:
        from_attributes = True


class EventSessionCreate(BaseModel):
    start_date: datetime
    end_date: datetime


class EventSessionUpdate(EventSessionCreate):
    registration_closed: bool = False


class EventSessionRead(EventSessionUpdate):
    id: uuid.UUID
    is_passed: bool
    accepted_registrations_count: int
    event_id: uuid.UUID

    class Config:
        from_attributes = True


class EventSessionReadFriends(EventSessionRead):
    friends: List[UserReadShort] | None = None


class EventSessionReadFull(EventSessionRead):
    event: EventReadShort

    class Config:
        from_attributes = True


class EventSessionWithStatus(EventSessionRead):
    status: EventRegistrationStatus | None = None

    class Config:
        from_attributes = True


class EventSessionRegistration(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    user: EventUser
    status: EventRegistrationStatus

    class Config:
        from_attributes = True


class EventSessionRegistrationFull(EventSessionRegistration):
    session: EventSessionReadFull

    class Config:
        from_attributes = True


class EventSessionStats(BaseModel):
    all: int
    accepted: int
    rejected: int
    pending: int

    class Config:
        from_attributes = True


class EventExpertCreate(BaseModel):
    name: str
    position: str


class EventExpertUpdate(EventExpertCreate):
    order: int


class EventExpertRead(EventExpertUpdate):
    id: uuid.UUID
    image: ImageLink | None = None

    class Config:
        from_attributes = True


class EventRead(EventReadShort):
    counterparty: CounterpartyInfo
    detail_image: ImageLink | None = None
    is_passed: bool
    users_count: int
    interested_users_count: int
    views_count: int
    rating: float
    experts: List[EventExpertRead]
    has_sessions: bool
    has_passed_sessions: bool

    class Config:
        from_attributes = True


class EventReadWeight(EventRead):
    weighted_score: float = 0.0


class EventReadFull(EventRead):
    views_count: int

    class Config:
        from_attributes = True


class CreateEventReview(BaseModel):
    text: str = Field(max_length=500)
    rating: int = Field(ge=1, le=5)


class ReadEventReviewShort(CreateEventReview):
    id: uuid.UUID
    created_at: datetime
    user: UserReadShort

    class Config:
        from_attributes = True


class ReadEventReview(ReadEventReviewShort):

    event: EventReadShort

    class Config:
        from_attributes = True


class EventStatsDay(BaseModel):
    date: date
    views_count: int
    registrations_count: int
    interested_count: int
    reviews_count: int

    class Config:
        from_attributes = True


class EventStats(BaseModel):
    views_count: int
    registrations_count: int
    interested_count: int
    reviews_count: int
    stats: List[EventStatsDay]

    class Config:
        from_attributes = True
