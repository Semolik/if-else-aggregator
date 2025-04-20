from sqlalchemy import case, desc, and_, or_
import uuid
from datetime import datetime
from typing import List, Literal, Optional
from pydantic import Tag
from sqlalchemy import delete, select, desc, func, update
from sqlalchemy.orm import selectinload
from geoalchemy2.functions import ST_GeomFromText
from models.user_models import FriendRelation, User
from models.categories_models import Category
from models.files_models import Image
from cruds.base_crud import BaseCRUD
from models.events_models import City, Event, EventInvitation, EventInviteStatus, EventTagRelation, EventUserInterested
from models.counterparty_models import Counterparty, CounterpartyRequest


class EventsCRUD(BaseCRUD):

    async def create_event(
        self,
        name: str,
        description: str,
        counterparty_id: uuid.UUID,
        start_date: datetime,
        end_date: datetime,
        link: str,
        online: bool,
        location: Optional[str],
        latitude: Optional[float],
        city_id: Optional[uuid.UUID],
        longitude: float,
        preview_image_id: uuid.UUID,
        detail_image_id: Optional[uuid.UUID],
        tags_ids: List[uuid.UUID],
        category_id: uuid.UUID
    ) -> Event:

        event = await self.create(Event(
            name=name,
            link=link,
            description=description,
            counterparty_id=counterparty_id,
            start_date=start_date,
            end_date=end_date,
            preview_image_id=preview_image_id,
            category_id=category_id,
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
        link: str,
        location: str,
        category_id: uuid.UUID,
        latitude: Optional[float],
        longitude: Optional[float],
        city_id: Optional[uuid.UUID],
        tags_ids: List[uuid.UUID]
    ) -> Event:
        event.name = name
        event.description = description
        event.start_date = start_date
        event.end_date = end_date
        event.link = link
        event.online = online
        event.location = location
        event.coordinates = ST_GeomFromText(
            f'POINT({longitude} {latitude})', 4326) if latitude and longitude else None
        event.city_id = city_id
        event.category_id = category_id

        current_tags_ids = set([tag.id for tag in event.tags])
        new_tags_ids = set(tags_ids)
        tags_to_add = new_tags_ids - current_tags_ids
        tags_to_remove = current_tags_ids - new_tags_ids
        for tag_id in tags_to_add:
            await self.create(EventTagRelation(
                event_id=event.id,
                tag_id=tag_id
            ))
        if tags_to_remove:
            await self.db.execute(
                delete(EventTagRelation).where(
                    EventTagRelation.event_id == event.id,
                    EventTagRelation.tag_id.in_(list(tags_to_remove))
                )
            )

        return await self.update(event)

    @staticmethod
    def get_load_event_relations():
        return [
            selectinload(Event.tags),
            selectinload(Event.counterparty),
            selectinload(Event.preview_image),
            selectinload(Event.detail_image),
            selectinload(Event.category),
            selectinload(Event.city),
            selectinload(Event.counterparty).options(
                selectinload(Counterparty.last_accepted_request).options(
                    selectinload(CounterpartyRequest.sphere),
                ),
                selectinload(Counterparty.contacts),
            )
        ]

    async def get_event_by_id(self, event_id: uuid.UUID, load_relations: bool = False) -> Optional[Event]:
        with self.db.no_autoflush:
            query = select(Event).where(Event.id == event_id)
            if load_relations:
                query = query.options(
                    *self.get_load_event_relations()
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
            ).outerjoin(City, Event.city_id == City.id).where(
                Counterparty.id.in_(select(accepted_counterparty_subquery)),
                func.ST_Contains(
                    func.ST_MakeEnvelope(
                        lower_left_longitude, lower_left_latitude,
                        upper_right_longitude, upper_right_latitude,
                        4326
                    ),
                    case(
                        (Event.coordinates != None, Event.coordinates),
                        (Event.coordinates == None, City.coordinates)
                    )
                )
            ).order_by(desc(Event.start_date))

            query = query.options(
                *self.get_load_event_relations()
            )
            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_interested_events(
        self,
        user_id: uuid.UUID,
        status: Literal["all", "upcoming", "past", "now"],
        query_string: str | None = None,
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
                *self.get_load_event_relations()
            )
            if status == "upcoming":
                query = query.where(Event.start_date > datetime.now())
            elif status == "past":
                query = query.where(Event.start_date < datetime.now())
            elif status == "now":
                # В течении сегодня
                query = query.where(func.date(Event.start_date)
                                    == func.current_date())
            if query_string:
                query = query.where(Event.name.ilike(f'%{query_string}%'))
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
    ) -> EventUserInterested:
        return await self.create(EventUserInterested(
            event_id=event_id,
            user_id=user_id,
        ))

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
                *self.get_load_event_relations()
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
        return await self.update(event)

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
        return await self.update(event)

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
        return await self.update(event)

    async def get_category_events(self, category_id: uuid.UUID, sort_by: Literal['date', 'popularity'] = 'date', page: int = 1, page_size: int = 10):
        end = page * page_size
        start = end - page_size
        query = select(Event).join(
            Category,
            Event.category_id == Category.id
        ).where(Category.id == category_id)
        if sort_by == 'popularity':
            popularity_subquery = (
                select(EventUserInterested.event_id, func.count(
                    EventUserInterested.user_id).label("popularity"))
                .group_by(EventUserInterested.event_id)
                .subquery()
            )
            query = query.outerjoin(
                popularity_subquery,
                Event.id == popularity_subquery.c.event_id
            ).order_by(
                popularity_subquery.c.popularity.desc().nullslast()
            )
        else:
            query = query.order_by(Event.start_date.desc())
        query = query.slice(start, end)
        query = query.options(
            *self.get_load_event_relations()
        )
        result = await self.db.execute(query)
        return result.scalars().all()

    async def create_event_invitation(
        self,
            from_user_id: uuid.UUID,
            to_user_id: uuid.UUID,
            event_id: uuid.UUID
    ) -> EventInvitation:
        return await self.create(EventInvitation(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            event_id=event_id
        ))

    async def get_event_invitation_by_from_and_to_user(
        self,
        from_user_id: uuid.UUID,
        to_user_id: uuid.UUID,
        event_id: uuid.UUID
    ) -> Optional[EventInvitation]:
        with self.db.no_autoflush:
            query = select(EventInvitation).where(
                EventInvitation.from_user_id == from_user_id,
                EventInvitation.to_user_id == to_user_id,
                EventInvitation.event_id == event_id
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def get_event_invitation(
        self,
        event_invitation_id: uuid.UUID
    ) -> EventInvitation:
        with self.db.no_autoflush:
            query = select(EventInvitation).where(
                EventInvitation.id == event_invitation_id
            ).options(
                *self.get_event_invitations_relation_options()
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def update_event_invitation_viewed(
        self,
        event_invitation: EventInvitation,
        viewed: bool
    ) -> EventInvitation:
        event_invitation.viewed = viewed
        return await self.update(event_invitation)

    async def update_event_invitation_status(
        self,
        event_invitation: EventInvitation,
        status: EventInviteStatus
    ) -> EventInvitation:
        event_invitation.status = status
        return await self.update(event_invitation)

    async def get_event_invitations_by_user_id(
            self,
            user_id: uuid.UUID,
            page: int = 1,
            page_size: int = 10,
    ) -> List[EventInvitation]:
        with self.db.no_autoflush:
            query = select(EventInvitation).where(
                EventInvitation.to_user_id == user_id,
            ).order_by(desc(EventInvitation.created_at))

            query = query.options(
                *self.get_event_invitations_relation_options()
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def set_all_event_invitations_viewed(
        self,
        user_id: uuid.UUID
    ) -> None:
        with self.db.no_autoflush:
            await self.db.execute(
                update(EventInvitation).where(
                    EventInvitation.to_user_id == user_id,
                    EventInvitation.viewed == False
                ).values(viewed=True)
            )

    async def get_unviewed_event_invitations_count(
        self,
        user_id: uuid.UUID
    ) -> int:
        with self.db.no_autoflush:
            query = select(func.count(EventInvitation.id)).where(
                EventInvitation.to_user_id == user_id,
                EventInvitation.viewed == False
            )
            result = await self.db.execute(query)
            return result.scalar() or 0

    async def get_events_by_tag(
        self,
        tag_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10
    ) -> List[Event]:
        with self.db.no_autoflush:
            query = select(Event).join(
                EventTagRelation,
                EventTagRelation.event_id == Event.id
            ).where(
                EventTagRelation.tag_id == tag_id
            ).order_by(desc(Event.start_date))

            query = query.options(
                *self.get_load_event_relations()
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def search_events(
            self,
            query_string: str | None = None,
            online: Optional[bool] = None,
            tags_ids: Optional[List[uuid.UUID]] = None,
            date_from: Optional[datetime] = None,
            date_to: Optional[datetime] = None,
            city_id: Optional[uuid.UUID] = None, limit: int = 10) -> List[Event]:

        with self.db.no_autoflush:
            # events with accepted counterparty
            accepted_counterparty_subquery = select(CounterpartyRequest.counterparty_id).where(
                CounterpartyRequest.accepted == True
            ).distinct().subquery()
            query = select(Event).join(
                Counterparty,
                Event.counterparty_id == Counterparty.id
            ).where(
                Counterparty.id.in_(accepted_counterparty_subquery)
            )
            if online is not None:
                query = query.where(Event.online == online)
            if tags_ids:
                query = query.join(EventTagRelation).where(
                    EventTagRelation.tag_id.in_(tags_ids)
                )
            if date_from:
                query = query.where(Event.start_date >= date_from)
            if date_to:
                query = query.where(Event.start_date <= date_to)
            if city_id:
                query = query.where(Event.city_id == city_id)
            if query_string:
                query = query.where(Event.name.ilike(f'%{query_string}%'))

            query = query.order_by(desc(Event.start_date)).limit(limit)
            query = query.options(
                *self.get_load_event_relations()
            )
            result = await self.db.execute(query)
            return result.scalars().all()

    async def read_new_users(self, event_id: uuid.UUID):
        await self.db.execute(
            update(EventUserInterested).where(
                EventUserInterested.event_id == event_id,
                EventUserInterested.viewed == False
            ).values(viewed=True)
        )
        await self.db.commit()

    async def get_event_users(
        self,
        event_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10
    ) -> List[EventUserInterested]:
        with self.db.no_autoflush:
            query = select(User).join(
                EventUserInterested,
                EventUserInterested.user_id == User.id
            ).where(
                EventUserInterested.event_id == event_id
            ).order_by(desc(EventUserInterested.created_at))
            query = query.options(
                selectinload(User.image)
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)
            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_event_public_users(self, event_id: uuid.UUID, page: int, query_string: str, page_size: int = 30):
        end = page * page_size
        start = end-page_size
        query = select(User).join(
            EventUserInterested,
            EventUserInterested.user_id == User.id
        ).where(
            User.events_private == False,
            EventUserInterested.event_id == event_id
        )
        if query_string:
            query = query.where(
                User.name.ilike(f'%{query_string}%')
            )
        query = query.order_by(desc(EventUserInterested.created_at)).options(
            selectinload(User.image))
        query = query.slice(start, end)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_event_friends(
            self,
            event_id: uuid.UUID,
            user_id: uuid.UUID,
    ) -> List[EventUserInterested]:
        with self.db.no_autoflush:
            query = (
                select(User)
                .join(
                    EventUserInterested,
                    EventUserInterested.user_id == User.id
                )
                .join(
                    FriendRelation,
                    and_(
                        or_(
                            and_(FriendRelation.friend_user_id == User.id,
                                 FriendRelation.user_id == user_id),
                            and_(FriendRelation.user_id == User.id,
                                 FriendRelation.friend_user_id == user_id)
                        ),
                        FriendRelation.accepted == True
                    )
                )
                .where(
                    EventUserInterested.event_id == event_id,
                    User.id != user_id
                )
                .order_by(desc(EventUserInterested.created_at))
            )
            query = query.options(selectinload(User.image))
            result = await self.db.execute(query)
            return result.scalars().all()

    def get_event_invitations_relation_options(self):
        return [
            selectinload(EventInvitation.event).options(
                *self.get_load_event_relations()
            ),
            selectinload(EventInvitation.from_user).options(
                selectinload(User.image)
            ),
            selectinload(EventInvitation.to_user).options(
                selectinload(User.image)
            ),
        ]

    async def get_event_invitations_users_by_event_id(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> List[EventInvitation]:
        with self.db.no_autoflush:
            query = select(EventInvitation).where(
                EventInvitation.event_id == event_id,
                EventInvitation.from_user_id == user_id
            ).order_by(desc(EventInvitation.created_at))
            query = query.options(
                *self.get_event_invitations_relation_options()
            )
            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_sent_event_invitations_by_user_id(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10
    ) -> List[EventInvitation]:
        with self.db.no_autoflush:
            query = select(EventInvitation).where(
                EventInvitation.from_user_id == user_id
            ).order_by(desc(EventInvitation.created_at))
            query = query.options(
                *self.get_event_invitations_relation_options()
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()
