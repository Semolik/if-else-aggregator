
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import asc, select, desc, func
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
    ) -> City:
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
        query = (
            select(Event)
            .where(
                Event.city_id == city_id,
                Event.is_passed == False,
            )
            .options(*EventsCRUD.get_load_event_relations())
            .order_by(
                (Event.order > 0).desc(),  # Сначала те, у кого order > 0
                Event.order.desc(),         # Среди них — по убыванию order
                desc(Event.start_date)      # Потом по дате
            )
        )
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_popular_events_by_city(
        self,
        city_id: uuid.UUID = None,
        query_string: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> List[Event]:

        popularity_subquery = (
            select(
                EventUserInterested.event_id,
                func.count(EventUserInterested.user_id).label("popularity")
            )
            .group_by(EventUserInterested.event_id)
            .subquery()
        )

        accepted_counterparty_subquery = select(CounterpartyRequest.counterparty_id).where(
            CounterpartyRequest.accepted == True
        ).distinct().subquery()
        query = (
            select(Event)
            .join(Counterparty, Event.counterparty_id == Counterparty.id)
            .outerjoin(popularity_subquery, Event.id == popularity_subquery.c.event_id)
            .where(

                Counterparty.id.in_(accepted_counterparty_subquery),
                Event.start_date >= func.current_timestamp()
            )

        )

        if city_id:
            query = query.where(Event.city_id == city_id)
        if query_string:
            query = query.where(func.lower(
                Event.name).contains(func.lower(query_string)))
        query = query.order_by(
            popularity_subquery.c.popularity.desc().nullslast(),
            Event.start_date
        )
        end = page * page_size
        start = end - page_size
        query = query.slice(start, end)
        query = query.options(*EventsCRUD.get_load_event_relations())

        result = await self.db.execute(query)
        return result.scalars().all()
