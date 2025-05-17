import asyncio
from sqlalchemy import Date, Float, case, cast, desc, and_, nullslast, or_
import uuid
from datetime import datetime, time, timedelta
from typing import List, Literal, Optional
from pgvector.sqlalchemy import Vector
from sqlalchemy import delete, select, desc, func, update, nulls_last
from sqlalchemy.orm import selectinload
from geoalchemy2.functions import ST_GeomFromText
from utilities.vectors import update_event_tag_vector
from models.views_models import View
from models.user_models import FriendRelation, User
from models.categories_models import Category
from models.files_models import Image
from cruds.base_crud import BaseCRUD
from models.events_models import City, Event, EventExpert, EventInvitation, EventInviteStatus, EventRegistration, EventRegistrationStatus, EventReview, EventSession, EventTagRelation, EventUserInterested
from models.counterparty_models import Counterparty, CounterpartyRequest
from core.config import settings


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
        category_id: uuid.UUID,
        order: int = 0,
        periodic: bool = False,
        use_marking: bool = False,
    ) -> Event:
        if periodic:
            start_date = start_date.replace(
                hour=0, minute=0, second=0, microsecond=0)
            end_date = end_date.replace(
                hour=23, minute=59, second=0, microsecond=0)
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
            use_marking=use_marking,
            location=location,
            periodic=periodic,
            coordinates=ST_GeomFromText(
                f'POINT({longitude} {latitude})', 4326) if latitude and longitude else None,
            city_id=city_id,
            order=order,
        ))

        for tag_id in tags_ids:
            await self.create(EventTagRelation(
                event_id=event.id,
                tag_id=tag_id
            ))
        # await update_event_tag_vector(
        #     session=self.db, event=event, tag_ids=tags_ids
        # )
        loop = asyncio.get_event_loop()
        await loop.create_task(
            update_event_tag_vector(
                session=self.db, event=event, tag_ids=tags_ids
            )
        )
        return event

    async def create_event_session(
            self,
            event_id: uuid.UUID,
            start_date: datetime,
            end_date: datetime,
    ):

        start_date = start_date.replace(
            hour=0, minute=0, second=0, microsecond=0)
        end_date = end_date.replace(
            hour=23, minute=59, second=0, microsecond=0)
        return await self.create(EventSession(
            event_id=event_id,
            start_date=start_date,
            end_date=end_date,
        ))

    async def update_event_order(
        self,
        event: Event,
        order: int
    ) -> Event:
        event.order = order
        return await self.update(event)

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
        periodic: bool,
        tags_ids: List[uuid.UUID],
        use_marking: bool,
    ) -> Event:
        if periodic:
            start_date = start_date.replace(
                hour=0, minute=0, second=0, microsecond=0)
            end_date = end_date.replace(
                hour=23, minute=59, second=0, microsecond=0)
        event.name = name
        event.description = description
        event.start_date = start_date
        event.end_date = end_date
        event.link = link
        event.online = online
        event.periodic = periodic
        event.location = location
        event.use_marking = use_marking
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
            ),
            selectinload(Event.experts).options(
                selectinload(EventExpert.image)
            ),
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
                ),
                Event.is_passed == False
            ).order_by(desc(Event.order), desc(Event.start_date))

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
            session_id: uuid.UUID
    ) -> EventInvitation:
        return await self.create(EventInvitation(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            session_id=session_id
        ))

    async def get_event_invitation_by_from_and_to_user(
        self,
        from_user_id: uuid.UUID,
        to_user_id: uuid.UUID,
        session_id: uuid.UUID
    ) -> Optional[EventInvitation]:
        with self.db.no_autoflush:
            query = select(EventInvitation).where(
                EventInvitation.from_user_id == from_user_id,
                EventInvitation.to_user_id == to_user_id,
                EventInvitation.session_id == session_id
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

            query = query.order_by(desc(Event.order), desc(
                Event.start_date)).limit(limit)
            query = query.options(
                *self.get_load_event_relations()
            )
            result = await self.db.execute(query)
            return result.scalars().all()

    def get_event_invitations_relation_options(self):
        return [
            selectinload(EventInvitation.session).options(
                selectinload(EventSession.event).options(
                    *self.get_load_event_relations()
                )
            ),
            selectinload(EventInvitation.from_user).options(
                selectinload(User.image)
            ),
            selectinload(EventInvitation.to_user).options(
                selectinload(User.image)
            ),
        ]

    async def get_sent_event_invitations_by_user_id(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10
    ) -> List[EventInvitation]:
        with self.db.no_autoflush:
            query = select(EventInvitation).join(EventSession, EventSession.id == EventInvitation.session_id).where(
                EventInvitation.from_user_id == user_id
            ).order_by(desc(EventSession.start_date))
            query = query.options(
                *self.get_event_invitations_relation_options()
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def user_has_event_review(self, user_id: uuid.UUID, event_id: uuid.UUID) -> bool:
        with self.db.no_autoflush:
            query = select(EventReview).where(
                EventReview.user_id == user_id,
                EventReview.event_id == event_id
            )
            result = await self.db.execute(query)
            return result.scalars().first() is not None

    async def create_event_review(
        self,
        user_id: uuid.UUID,
        event_id: uuid.UUID,
        text: str,
        rating: int
    ) -> EventReview:
        return await self.create(EventReview(
            user_id=user_id,
            event_id=event_id,
            text=text,
            rating=rating
        ))

    async def get_event_review_by_id(
        self,
        event_review_id: uuid.UUID
    ) -> Optional[EventReview]:
        with self.db.no_autoflush:
            query = select(EventReview).where(
                EventReview.id == event_review_id
            ).options(
                selectinload(EventReview.event).options(
                    *self.get_load_event_relations()
                ),
                selectinload(EventReview.user).options(
                    selectinload(User.image)
                )
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def get_event_reviews(
        self,
        event_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10
    ) -> List[EventReview]:
        with self.db.no_autoflush:
            query = select(EventReview).where(
                EventReview.event_id == event_id
            ).options(
                selectinload(EventReview.user).options(
                    selectinload(User.image)
                ),
            ).order_by(desc(EventReview.created_at))

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def update_event_review(
        self,
        event_review: EventReview,
        text: str,
        rating: int
    ) -> EventReview:
        event_review.text = text
        event_review.rating = rating
        return await self.update(event_review)

    async def get_event_session_registration_status(
        self,
        session_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[EventRegistrationStatus]:
        with self.db.no_autoflush:
            query = select(EventRegistration.status).join(
                EventSession, EventSession.id == EventRegistration.session_id
            ).where(
                EventSession.id == session_id,
                EventRegistration.user_id == user_id
            )

            result = await self.db.execute(query)
            return result.scalars().first()

    async def get_user_events_registrations(
        self,
        user_id: uuid.UUID,
        query_string: str | None = None,
        status:  Literal["all", "upcoming", "past", "now"] = "all",
        page: int = 1,
        page_size: int = 10
    ) -> List[EventRegistration]:
        with self.db.no_autoflush:
            query = select(EventRegistration).where(
                EventRegistration.user_id == user_id
            ).join(
                EventSession, EventSession.id == EventRegistration.session_id).join(Event, Event.id == EventSession.event_id)
            if status == "upcoming":
                query = query.where(Event.start_date > datetime.now())
            elif status == "past":
                query = query.where(Event.start_date < datetime.now())
            elif status == "now":
                query = query.where(func.date(Event.start_date)
                                    == func.current_date())
            if query_string:
                query = query.where(
                    Event.name.ilike(f'%{query_string}%')
                )
            query = query.options(
                selectinload(EventRegistration.session).options(
                    selectinload(EventSession.event).options(
                        *self.get_load_event_relations()
                    )
                )
            )

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_event_experts(
        self,
        event_id: uuid.UUID
    ) -> List[EventExpert]:
        with self.db.no_autoflush:
            query = select(EventExpert).where(
                EventExpert.event_id == event_id
            ).order_by(EventExpert.order).options(
                selectinload(EventExpert.image)
            )
            result = await self.db.execute(query)
            return result.scalars().all()

    async def create_event_expert(
        self,
        event_id: uuid.UUID,
        name: str,
        position: str,
        order: int,
        image_id: uuid.UUID | None = None
    ) -> EventExpert:
        return await self.create(EventExpert(
            event_id=event_id,
            name=name,
            position=position,
            order=order,
            image_id=image_id
        ))

    async def get_event_expert_by_id(
        self,
        event_expert_id: uuid.UUID
    ) -> Optional[EventExpert]:
        with self.db.no_autoflush:
            query = select(EventExpert).where(
                EventExpert.id == event_expert_id
            ).options(
                selectinload(EventExpert.image)
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def update_event_expert(
        self,
        event_expert: EventExpert,
        name: str,
        position: str,
        order: int,
    ) -> EventExpert:
        event_expert.name = name
        event_expert.position = position
        event_expert.order = order
        return await self.update(event_expert)

    async def update_event_expert_image(
        self,
        event_expert: EventExpert,
        image_id: uuid.UUID
    ) -> EventExpert:
        temp_id = event_expert.image_id
        event_expert.image_id = image_id
        expert = await self.update(event_expert)
        if temp_id:
            await self.db.execute(
                delete(Image).where(Image.id == temp_id)
            )
        return expert

    async def delete_event_expert_image(
        self,
        event_expert: EventExpert
    ) -> EventExpert:
        temp_id = event_expert.image_id
        event_expert.image_id = None
        expert = await self.update(event_expert)
        if temp_id:
            await self.db.execute(
                delete(Image).where(Image.id == temp_id)
            )
        return expert

    async def get_event_session_by_id(
        self,
        event_session_id: uuid.UUID
    ) -> Optional[EventSession]:
        with self.db.no_autoflush:
            query = select(EventSession).where(
                EventSession.id == event_session_id
            ).options(
                selectinload(EventSession.event).options(
                    *self.get_load_event_relations()
                )
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def get_event_sessions(
        self,
        event_id: uuid.UUID,
        filter_past: bool = False,
    ) -> List[EventSession]:
        with self.db.no_autoflush:
            query = select(EventSession).where(
                EventSession.event_id == event_id
            ).order_by(EventSession.start_date)
            if filter_past:
                query = query.where(
                    func.date(EventSession.start_date) >= func.current_date())
            result = await self.db.execute(query)
            return result.scalars().all()

    async def update_event_session(
        self,
        event_session: EventSession,
        start_date: datetime,
        end_date: datetime,
        registration_closed: bool = False
    ) -> EventSession:
        event_session.start_date = start_date
        event_session.end_date = end_date
        event_session.registration_closed = registration_closed
        return await self.update(event_session)

    async def get_event_sessions_count(
        self,
        event_id: uuid.UUID
    ) -> int:
        with self.db.no_autoflush:
            query = select(func.count(EventSession.id)).where(
                EventSession.event_id == event_id
            )
            result = await self.db.execute(query)
            return result.scalar() or 0

    async def register_to_event_session(self, session_id: uuid.UUID, user_id: uuid.UUID):
        return await self.create(
            EventRegistration(
                session_id=session_id,
                user_id=user_id
            )
        )

    async def get_event_session_registrations(
        self,
        session_id: uuid.UUID,
        query_string: str | None = None,
        status: Literal["all", *
                        [e.value for e in EventRegistrationStatus]] = "all",  # type: ignore
        page: int = 1,
        public: bool | None = None,
        page_size: int = 10
    ) -> List[EventRegistration]:
        with self.db.no_autoflush:
            query = select(EventRegistration).where(
                EventRegistration.session_id == session_id
            ).options(
                selectinload(EventRegistration.user).options(
                    selectinload(User.image)
                )
            ).order_by(desc(EventRegistration.created_at))
            if query_string:
                query = query.join(User).where(
                    or_(
                        User.name.ilike(f'%{query_string}%'),
                        User.phone.ilike(f'%{query_string}%')
                    )
                )
            if status != "all":
                query = query.where(
                    EventRegistration.status == EventRegistrationStatus[
                        status.upper()
                    ]
                )
            if public is not None:
                query = query.where(
                    User.events_private == public
                )
            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_event_registration_by_id(
        self,
        event_registration_id: uuid.UUID
    ) -> Optional[EventRegistration]:
        with self.db.no_autoflush:
            query = select(EventRegistration).where(
                EventRegistration.id == event_registration_id
            ).options(
                selectinload(EventRegistration.user).options(
                    selectinload(User.image)
                ),
                selectinload(EventRegistration.session).options(
                    selectinload(EventSession.event).options(
                        *self.get_load_event_relations()
                    )
                )
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def update_event_registration(
        self,
        event_registration: EventRegistration,
        status: EventRegistrationStatus
    ) -> EventRegistration:
        event_registration.status = status
        return await self.update(event_registration)

    async def get_event_session_registered_friends(
        self,
        session_id: uuid.UUID,
        user_id: uuid.UUID,
        page: int = 1,
        query_string: str = None,
        page_size: int = 10
    ):
        end = page * page_size
        start = end - page_size
        with self.db.no_autoflush:
            is_registered_subquery = select(func.count(EventRegistration.id)).where(
                EventRegistration.session_id == session_id,
                EventRegistration.user_id == User.id
            ).correlate(User).scalar_subquery()
            invitation_id = select(EventInvitation.id).where(
                EventInvitation.session_id == session_id,
                EventInvitation.to_user_id == User.id
            ).correlate(User)
            query = select(
                *[getattr(User, col.name).label(col.name)
                  for col in User.__table__.columns],
                is_registered_subquery.label("is_registered"),
                invitation_id.label("invitation_id")
            ).select_from(User).join(
                FriendRelation,
                self._get_friends_join_condition(user_id)
            ).outerjoin(
                EventRegistration,
                (EventRegistration.user_id == User.id) &
                (EventRegistration.session_id == session_id)
            ).where(
                User.id != user_id
            )
            if query_string:
                query = query.where(
                    User.name.ilike(f'%{query_string}%')
                )
            query = query.order_by(
                is_registered_subquery.desc(), User.name).slice(start, end)
            result = await self.db.execute(query)
            return result.all()

    async def get_event_sessions_out_of_range(
        self,
        event_id: uuid.UUID,
        start_date: datetime,
        end_date: datetime
    ) -> List[EventSession]:
        with self.db.no_autoflush:
            query = select(EventSession).where(
                EventSession.event_id == event_id,
                or_(
                    EventSession.start_date < start_date,
                    EventSession.end_date > end_date
                )
            )
            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_user_event_review(
        self,
        user_id: uuid.UUID,
        event_id: uuid.UUID
    ) -> Optional[EventReview]:
        with self.db.no_autoflush:
            query = select(EventReview).where(
                EventReview.user_id == user_id,
                EventReview.event_id == event_id
            ).options(
                selectinload(EventReview.user).options(
                    selectinload(User.image)
                )
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def get_event_sessions_out_of_range_count(
        self,
        event_id: uuid.UUID,
        start_date: datetime,
        end_date: datetime
    ) -> int:
        with self.db.no_autoflush:
            query = select(func.count(EventSession.id)).where(
                EventSession.event_id == event_id,
                or_(
                    EventSession.start_date < start_date,
                    EventSession.end_date > end_date
                )
            )
            result = await self.db.execute(query)
            return result.scalar() or 0

    async def get_event_session_stats(
        self,
        session_id: uuid.UUID
    ):
        with self.db.no_autoflush:
            # надо чтобы вернул объект с полями all, accepted, rejected, pending в одном запросе
            query = select(
                func.count(EventRegistration.id).label('all'),
                func.count(case(
                    (EventRegistration.status ==
                     EventRegistrationStatus.ACCEPTED, 1),
                    else_=None
                )).label('accepted'),
                func.count(case(
                    (EventRegistration.status ==
                     EventRegistrationStatus.REJECTED, 1),
                    else_=None
                )).label('rejected'),
                func.count(case(
                    (EventRegistration.status == EventRegistrationStatus.PENDING, 1),
                    else_=None
                )).label('pending')
            ).where(
                EventRegistration.session_id == session_id
            )
            result = await self.db.execute(query)
            return result.first()

    async def get_public_interested_users(
        self,
        event_id: uuid.UUID,
        query_string: str | None = None,
        page: int = 1,
        page_size: int = 10
    ):
        with self.db.no_autoflush:
            query = select(User).join(
                EventUserInterested,
                EventUserInterested.user_id == User.id
            ).where(
                EventUserInterested.event_id == event_id,
                User.events_private == False
            ).order_by(desc(EventUserInterested.created_at)).options(
                selectinload(User.image)
            )

            if query_string:
                query = query.where(User.name.ilike(f'%{query_string}%'))

            end = page * page_size
            start = end - page_size
            query = query.slice(start, end)

            result = await self.db.execute(query)
            return result.scalars().all()

    def _get_friends_join_condition(self, user_id: uuid.UUID):

        return and_(or_(
            and_(
                FriendRelation.friend_user_id == user_id,
                FriendRelation.user_id == User.id
            ),
            and_(
                FriendRelation.friend_user_id == User.id,
                FriendRelation.user_id == user_id
            ),
        ), FriendRelation.accepted == True)

    async def get_event_registrations_friends_count(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> int:
        with self.db.no_autoflush:
            query = select(func.count(func.distinct(User.id))).join(
                EventRegistration,
                EventRegistration.user_id == User.id
            ).join(
                EventSession,
                EventSession.id == EventRegistration.session_id
            ).join(
                FriendRelation,
                self._get_friends_join_condition(user_id)
            ).where(
                EventSession.event_id == event_id,
                EventRegistration.status == EventRegistrationStatus.ACCEPTED
            )
            result = await self.db.execute(query)
            return result.scalar() or 0

    async def get_event_sessions_with_friends(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> List[EventSession]:
        with self.db.no_autoflush:
            query = select(EventSession).join(
                EventRegistration,
                EventRegistration.session_id == EventSession.id
            ).join(
                User,
                EventRegistration.user_id == User.id
            ).join(
                FriendRelation,
                self._get_friends_join_condition(user_id)
            ).where(
                EventSession.event_id == event_id,
                EventRegistration.status == EventRegistrationStatus.ACCEPTED
            ).distinct()
            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_event_session_friends(
        self,
        session_id: uuid.UUID,
        user_id: uuid.UUID,
    ):
        with self.db.no_autoflush:
            query = select(User).join(
                EventRegistration,
                EventRegistration.user_id == User.id
            ) .join(
                FriendRelation,
                self._get_friends_join_condition(user_id)
            ).where(
                EventRegistration.session_id == session_id,
                EventRegistration.status == EventRegistrationStatus.ACCEPTED
            )
            result = await self.db.execute(query)
            return result.scalars().all()

    async def get_event_stats_by_period(
        self,
        start_date: datetime,
        end_date: datetime,
        event_id: uuid.UUID | None = None
    ) -> list[dict]:
        date_conditions = and_(
            EventRegistration.created_at >= start_date,
            EventRegistration.created_at <= end_date
        )
        registrations_query = select(
            cast(EventRegistration.created_at, Date).label("date"),
            func.count(EventRegistration.id).label("registrations_count")
        )
        if event_id:
            registrations_query = registrations_query.join(
                EventSession,
                EventRegistration.session_id == EventSession.id
            ).where(
                EventSession.event_id == event_id
            )
        registrations_subq = registrations_query.where(date_conditions) \
            .group_by(cast(EventRegistration.created_at, Date)) \
            .subquery()

        interested_conditions = and_(
            EventUserInterested.created_at >= start_date,
            EventUserInterested.created_at <= end_date
        )
        if event_id:
            interested_conditions = and_(
                interested_conditions,
                EventUserInterested.event_id == event_id
            )
        interested_subq = select(
            cast(EventUserInterested.created_at, Date).label("date"),
            func.count(EventUserInterested.user_id).label("interested_count")
        ).where(interested_conditions) \
            .group_by(cast(EventUserInterested.created_at, Date)) \
            .subquery()

        reviews_conditions = and_(
            EventReview.created_at >= start_date,
            EventReview.created_at <= end_date
        )
        if event_id:
            reviews_conditions = and_(
                reviews_conditions,
                EventReview.event_id == event_id
            )

        reviews_subq = select(
            cast(EventReview.created_at, Date).label("date"),
            func.count(EventReview.id).label("reviews_count")
        ).where(reviews_conditions) \
            .group_by(cast(EventReview.created_at, Date)) \
            .subquery()

        views_conditions = and_(
            View.created_at >= start_date,
            View.created_at <= end_date,
            View.entity_type == "event"
        )
        if event_id:
            views_conditions = and_(
                views_conditions,
                View.entity_id == event_id
            )

        views_subq = select(
            cast(View.created_at, Date).label("date"),
            func.count(View.id).label("views_count")
        ).where(views_conditions) \
            .group_by(cast(View.created_at, Date)) \
            .subquery()

        date_series = select(
            func.generate_series(
                cast(start_date, Date),
                cast(end_date, Date),
                timedelta(days=1)
            ).cast(Date).label("date")
        ).alias("date_series")

        query = (
            select(
                date_series.c.date,
                func.coalesce(registrations_subq.c.registrations_count, 0).label(
                    "registrations_count"),
                func.coalesce(interested_subq.c.interested_count,
                              0).label("interested_count"),
                func.coalesce(reviews_subq.c.reviews_count,
                              0).label("reviews_count"),
                func.coalesce(views_subq.c.views_count, 0).label("views_count")
            )
            .select_from(date_series)
            .outerjoin(registrations_subq, date_series.c.date == registrations_subq.c.date)
            .outerjoin(interested_subq, date_series.c.date == interested_subq.c.date)
            .outerjoin(reviews_subq, date_series.c.date == reviews_subq.c.date)
            .outerjoin(views_subq, date_series.c.date == views_subq.c.date)
            .order_by(date_series.c.date)
        )

        result = await self.db.execute(query)
        return result.all()

    async def get_event_total_stats(
        self,
        event_id: uuid.UUID | None = None
    ) -> dict:

        registrations_query = select(func.count(EventRegistration.id))

        if event_id:
            registrations_query = registrations_query.join(
                EventSession,
                EventRegistration.session_id == EventSession.id
            ).where(
                EventSession.event_id == event_id
            )

        interested_query = select(func.count(EventUserInterested.user_id))
        if event_id:
            interested_query = interested_query.where(
                EventUserInterested.event_id == event_id
            )

        reviews_query = select(func.count(EventReview.id))
        if event_id:
            reviews_query = reviews_query.where(
                EventReview.event_id == event_id
            )

        views_query = select(func.count(View.id)).where(
            View.entity_type == "event"
        )
        if event_id:
            views_query = views_query.where(
                View.entity_id == event_id
            )

        query = select(
            registrations_query.scalar_subquery().label("registrations_count"),
            interested_query.scalar_subquery().label("interested_count"),
            reviews_query.scalar_subquery().label("reviews_count"),
            views_query.scalar_subquery().label("views_count")
        )

        result = await self.db.execute(query)
        stats = result.mappings().one()
        return stats

    async def get_event_session_registration(self, session_id: uuid.UUID, user_id: uuid.UUID) -> Optional[EventRegistration]:
        with self.db.no_autoflush:
            query = select(EventRegistration).where(
                EventRegistration.session_id == session_id,
                EventRegistration.user_id == user_id
            )
            result = await self.db.execute(query)
            return result.scalars().first()

    async def reject_pending_event_session_registrations(
        self,
        session_id: uuid.UUID
    ) -> None:
        with self.db.no_autoflush:
            await self.db.execute(update(EventRegistration).where(
                EventRegistration.session_id == session_id,
                EventRegistration.status == EventRegistrationStatus.PENDING
            ).values(
                status=EventRegistrationStatus.REJECTED
            ))

    async def get_recommended_events(self, user_id: uuid.UUID, page: int, city_id: uuid.UUID | None = None,  page_size: int = 10):

        # Подзапрос: избранные пользователем события
        favorite_event_ids_select = (
            select(EventUserInterested.event_id)
            .where(EventUserInterested.user_id == user_id)
        )

        # Средний вектор интересов пользователя
        avg_vector_query = (
            select(func.avg(Event.tag_vector).cast(Vector(settings.MAX_TAGS)))
            .where(Event.id.in_(favorite_event_ids_select))
            .scalar_subquery()
        )

        similarity_expr = (
            1 - Event.tag_vector.cosine_distance(avg_vector_query)
        ).cast(Float)

        # Подзапрос: считаем, просматривал ли пользователь событие
        view_subquery = (
            select(View.entity_id)
            .where(
                View.entity_type == "event",
                View.user_id == user_id,
                View.entity_id == Event.id
            )
            .limit(1)
            .correlate(Event)
            .exists()
            .select()
        )

        # Флаг: 1 если пользователь смотрел, иначе 0
        is_viewed_by_user = case(
            (view_subquery, 1),
            else_=0
        ).cast(Float)

        # Популярность: просмотры + заинтересованные пользователи
        popularity_expr = (
            func.log(1 + Event.views_count) * 0.5 +
            func.log(1 + Event.interested_users_count) * 0.5
        )

        # Веса
        W_SIMILARITY = 0.6
        W_POPULARITY = 0.3
        W_VIEWED = 0.1  # вес, если пользователь уже смотрел событие

        weighted_score_expr = (
            W_SIMILARITY * similarity_expr +
            W_POPULARITY * popularity_expr +
            W_VIEWED * is_viewed_by_user
        )

        query = (
            select(Event, weighted_score_expr.label("weighted_score"))
            .where(~Event.id.in_(favorite_event_ids_select), Event.is_passed == False)
            .order_by(nulls_last(weighted_score_expr.desc()))

        )
        if city_id:
            query = query.where(Event.city_id == city_id)

        end = page_size * page
        start = end - page_size
        query = query.slice(start, end).options(
            *self.get_load_event_relations()
        )

        result = await self.db.execute(query)
        return result.all()
