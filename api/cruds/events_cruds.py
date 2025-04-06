import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import delete, select, desc, func
from sqlalchemy.orm import selectinload
from geoalchemy2.functions import ST_GeomFromText
from models.files_models import Image
from cruds.base_crud import BaseCRUD
from models.events_models import Event, EventTagRelation, EventUserInterested
from models.counterparty_models import Counterparty, CounterpartyRequest


class EventsCRUD(BaseCRUD):

    async def create_event(
        self,
        name: str,
        description: str,
        counterparty_id: uuid.UUID,
        start_date: datetime,
        end_date: datetime,
        online: bool,
        location: Optional[str],
        latitude: Optional[float],
        city_id: Optional[uuid.UUID],
        longitude: float,
        preview_image_id: uuid.UUID,
        detail_image_id: Optional[uuid.UUID],
        tags_ids: List[uuid.UUID],
    ) -> Event:

        event = await self.create(Event(
            name=name,
            description=description,
            counterparty_id=counterparty_id,
            start_date=start_date,
            end_date=end_date,
            preview_image_id=preview_image_id,
            detail_image_id=detail_image_id,
            online=online,
            location=location,
            coordinates=ST_GeomFromText(
                f'POINT({longitude} {latitude})', 4326) if latitude and longitude else None,
            city_id=city_id
        ))

        for tag_id in tags_ids:
            await self.create(EventTagRelation(
                event_id=event.id,
                tag_id=tag_id
            ))

        return event

    async def update_event(
        self,
        event: Event,
        name: str,
        description: str,
        start_date: datetime,
        end_date: datetime,
        online: bool,
        location: str,
        latitude: Optional[float],
        longitude: Optional[float],
        city_id: Optional[uuid.UUID],
    ) -> Event:
        event.name = name
        event.description = description
        event.start_date = start_date
        event.end_date = end_date
        event.online = online
        event.location = location
        event.coordinates = ST_GeomFromText(
            f'POINT({longitude} {latitude})', 4326) if latitude and longitude else None
        event.city_id = city_id
        return await self.update(event)

    async def get_event_by_id(self, event_id: uuid.UUID,  load_relations: bool = False) -> Optional[Event]:
        with self.db.no_autoflush:
            query = select(Event).where(Event.id == event_id)
            if load_relations:
                query = query.options(
                    selectinload(Event.tags),
                    selectinload(Event.counterparty),
                    selectinload(Event.preview_image),
                    selectinload(Event.detail_image),
                    selectinload(Event.city),
                    selectinload(Event.counterparty).options(
                        selectinload(Counterparty.last_accepted_request)
                    )
                )
            result = await self.db.execute(
                query
            )
            return result.scalars().first()

    async def get_events_in_area(self, lower_left_latitude: float, lower_left_longitude: float,
                                 upper_right_latitude: float, upper_right_longitude: float) -> List[Event]:
        with self.db.no_autoflush:
            accepted_counterparty_subquery = select(CounterpartyRequest.counterparty_id).where(
                CounterpartyRequest.accepted == True
            ).distinct().subquery()

            query = select(Event).join(
                Counterparty,
                Event.counterparty_id == Counterparty.id
            ).where(
                # Проверяем, что контрагент имеет принятую заявку
                Counterparty.id.in_(accepted_counterparty_subquery),

                # Проверяем, что событие находится в заданной области
                func.ST_Contains(
                    func.ST_MakeEnvelope(
                        lower_left_longitude, lower_left_latitude,
                        upper_right_longitude, upper_right_latitude,
                        4326
                    ),
                    Event.coordinates
                )
            ).order_by(desc(Event.start_date))

            # Загружаем связанные данные
            query = query.options(
                selectinload(Event.tags),
                selectinload(Event.city),
                selectinload(Event.counterparty).options(
                    selectinload(Counterparty.last_accepted_request)
                ),
                selectinload(Event.preview_image),
                selectinload(Event.detail_image)
            )

            # Выполняем запрос
            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_interested_events(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10
    ) -> List[Event]:
        with self.db.no_autoflush:
            query = select(Event).join(
                EventUserInterested,
                EventUserInterested.event_id == Event.id
            ).where(
                EventUserInterested.user_id == user_id
            ).order_by(desc(Event.start_date))

            query = query.options(
                selectinload(Event.tags),
                selectinload(Event.city),
                selectinload(Event.counterparty).options(
                    selectinload(Counterparty.last_accepted_request)
                ),
                selectinload(Event.preview_image),
                selectinload(Event.detail_image)
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_interested_event_relation(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[EventUserInterested]:
        with self.db.no_autoflush:
            query = select(EventUserInterested).where(
                EventUserInterested.event_id == event_id,
                EventUserInterested.user_id == user_id
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def create_interested_event_relation(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID,
        visited: bool = False
    ) -> EventUserInterested:
        return await self.create(EventUserInterested(
            event_id=event_id,
            user_id=user_id,
            visited=visited
        ))

    async def update_interested_event_relation(
        self,
        event_user_interested: EventUserInterested,
        visited: bool
    ) -> EventUserInterested:
        event_user_interested.visited = visited
        return await self.update(event_user_interested)

    async def get_user_interested_events(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10
    ) -> List[Event]:
        with self.db.no_autoflush:
            query = select(Event).join(
                EventUserInterested,
                EventUserInterested.event_id == Event.id
            ).where(
                EventUserInterested.user_id == user_id
            ).order_by(desc(Event.start_date))

            query = query.options(
                selectinload(Event.tags),
                selectinload(Event.city),
                selectinload(Event.counterparty),
                selectinload(Event.preview_image),
                selectinload(Event.detail_image)
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def update_detail_image(
        self,
        event: Event,
        detail_image_id: uuid.UUID
    ) -> Event:
        tmp_id = event.detail_image_id
        event.detail_image_id = detail_image_id
        if tmp_id:
            await self.db.execute(
                delete(Image).where(Image.id == tmp_id)
            )

    async def update_preview_image(
        self,
        event: Event,
        preview_image_id: uuid.UUID
    ) -> Event:
        tmp_id = event.preview_image_id
        event.preview_image_id = preview_image_id
        if tmp_id:
            await self.db.execute(
                delete(Image).where(Image.id == tmp_id)
            )

    async def delete_detail_image(
        self,
        event: Event
    ) -> Event:
        tmp_id = event.detail_image_id
        event.detail_image_id = None
        if tmp_id:
            await self.db.execute(
                delete(Image).where(Image.id == tmp_id)
            )
