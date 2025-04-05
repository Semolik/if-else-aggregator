from datetime import datetime
import json
from typing import List, Optional
import uuid
from pydantic import BaseModel, Field, model_validator, root_validator, validator
from sqlalchemy import func

from schemas.counterparties import CounterpartyInfo
from schemas.files import ImageLink
from schemas.tags import TagRead
from pydantic import field_validator
from geoalchemy2.shape import to_shape


class EventBase(BaseModel):
    name: str
    description: str
    start_date: datetime = Field(default_factory=datetime.now)
    end_date: datetime = Field(default_factory=datetime.now)
    online: bool
    location: str

    @field_validator('start_date', 'end_date')
    def remove_timezone(cls, value):
        """Удаление timezone из datetime"""
        if value.tzinfo is not None:
            return value.replace(tzinfo=None)
        return value


class EventCreate(EventBase):
    tags_ids: List[uuid.UUID]
    latitude: float
    longitude: float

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


class Coordinates(BaseModel):
    latitude: float
    longitude: float


class EventReadShort(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    start_date: datetime
    end_date: datetime
    online: bool
    location: str
    counterparty_id: uuid.UUID
    tags: List[TagRead]
    preview_image: ImageLink
    coordinates: Optional[Coordinates] = None

    @model_validator(mode='before')
    def validate_and_transform(cls, data):
        if hasattr(data, "__dict__") and hasattr(data, "__table__"):
            if hasattr(data, "coordinates") and data.coordinates:
                point = to_shape(data.coordinates)
                data.coordinates = Coordinates(
                    latitude=point.y,
                    longitude=point.x
                )
        return data


class EventRead(EventReadShort):
    counterparty: CounterpartyInfo
    detail_image: Optional[ImageLink] = None


class AreaInfo(BaseModel):
    lower_left: Coordinates
    upper_right: Coordinates


class InterestedStatus(BaseModel):
    interested: bool
    visited: bool
