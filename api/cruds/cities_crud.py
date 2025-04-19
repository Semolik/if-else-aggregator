
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, desc, func
from sqlalchemy.orm import selectinload
from geoalchemy2.functions import ST_GeomFromText
from cruds.events_cruds import EventsCRUD
from cruds.base_crud import BaseCRUD
from models.events_models import City, Event, EventTagRelation, EventUserInterested
from models.counterparty_models import Counterparty, CounterpartyRequest


class CitiesCRUD(BaseCRUD):
    async def create_city(
        self,
        name: str,
        latitude: float,
        longitude: float,
    ) -> Event:
        city = await self.create(City(
            name=name,
            coordinates=ST_GeomFromText(
                f'POINT({longitude} {latitude})', 4326)
        ))

        return city

    async def get_city_by_name(self, name: str) -> City:
        query = await self.db.execute(select(City).where(func.lower(City.name) == func.lower(name)))
        return query.scalars().first()

    async def get_city_by_id(self, city_id: uuid.UUID) -> City:
        query = await self.db.execute(select(City).where(City.id == city_id))
        return query.scalars().first()

    async def get_city_by_coordinates(self, latitude: float, longitude: float) -> City:
        query = await self.db.execute(select(City).where(
            City.coordinates == ST_GeomFromText(
                f'POINT({longitude} {latitude})', 4326)
        ))
        return query.scalars().first()

    async def get_used_cities(self) -> List[City]:
        query = await self.db.execute(select(City).join(Event, Event.city_id == City.id).distinct())
        return query.scalars().all()

    async def get_cities(self, query_string: Optional[str] = None) -> List[City]:
        query = select(City).order_by(City.name)
        if query_string:
            query = query.where(func.lower(
                City.name).contains(func.lower(query_string)))
        query = query.limit(20)
        query = await self.db.execute(query)
        return query.scalars().all()

    async def get_events_by_city(self, city_id: uuid.UUID) -> List[Event]:
        query = await self.db.execute(
            select(Event).where(Event.city_id == city_id, func.date(Event.start_date) >= func.current_date()).options(
                *EventsCRUD.get_load_event_relations(),
            ).order_by(desc(Event.start_date))
        )
        return query.scalars().all()
