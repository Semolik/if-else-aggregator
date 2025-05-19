import uuid

from sqlalchemy import Date, Text, and_, case, cast, desc, distinct, exists, func, literal, literal_column, or_, select, union, union_all
from sqlalchemy.orm import selectinload

from models.categories_models import Category
from models.user_models import FailedLoginAttempt, FingerprintBlock, LoginBlock, User, UserRole, VkOauthAccount
from cruds.base_crud import BaseCRUD
from models.tags_models import Tag, FavoriteTagRelation
from models.counterparty_models import Counterparty, CounterpartyFavoritesRelation, CounterpartyNotificationSubscription, CounterpartyRequest, CounterpartyType
from models.events_models import City, EventRegistrationStatus, EventUserInterested, EventTagRelation, Event, EventRegistration, EventSession, EventReview
from models.views_models import View
from datetime import date, datetime, timedelta


class StatsCRUD(BaseCRUD):
    async def get_event_stats_min_date(
            self, event_id: uuid.UUID | None = None
    ) -> date | None:
        min_date_queries = []

        reg_query = select(func.min(func.date(EventRegistration.created_at)))
        if event_id:
            reg_query = reg_query.join(
                EventSession,
                EventRegistration.session_id == EventSession.id
            ).where(EventSession.event_id == event_id)
        min_date_queries.append(reg_query)

        interested_query = select(
            func.min(func.date(EventUserInterested.created_at)))
        if event_id:
            interested_query = interested_query.where(
                EventUserInterested.event_id == event_id)
        min_date_queries.append(interested_query)

        reviews_query = select(func.min(func.date(EventReview.created_at)))
        if event_id:
            reviews_query = reviews_query.where(
                EventReview.event_id == event_id)
        min_date_queries.append(reviews_query)

        views_query = select(func.min(func.date(View.created_at))).where(
            View.entity_type == "event")
        if event_id:
            views_query = views_query.where(View.entity_id == event_id)
        min_date_queries.append(views_query)

        union_query = union(*[q.limit(1) for q in min_date_queries])

        min_dates_result = await self.db.execute(union_query)
        min_dates = [row[0]
                     for row in min_dates_result.all() if row[0] is not None]

        min_date_point = (datetime.now() - timedelta(days=7)).date()
        return min([min(min_dates), min_date_point]) if min_dates else min_date_point

    async def get_event_stats_by_period(
        self,
        start_date: date,
        end_date: date,
        event_id: uuid.UUID
    ) -> list[dict]:

        date_conditions = and_(
            func.date(EventRegistration.created_at) >= start_date,
            func.date(EventRegistration.created_at) <= end_date
        )

        registrations_query = select(
            func.date(EventRegistration.created_at).label(
                "date"),
            func.count(EventRegistration.id).label("registrations_count")
        )
        if event_id:
            registrations_query = registrations_query.join(
                EventSession,
                EventRegistration.session_id == EventSession.id
            ).where(EventSession.event_id == event_id)

        registrations_subq = registrations_query.where(date_conditions) \
            .group_by(func.date(EventRegistration.created_at)) \
            .subquery()

        interested_conditions = and_(
            func.date(EventUserInterested.created_at) >= start_date,
            func.date(EventUserInterested.created_at) <= end_date
        )
        if event_id:
            interested_conditions = and_(
                interested_conditions,
                EventUserInterested.event_id == event_id
            )

        interested_subq = select(
            func.date(EventUserInterested.created_at).label("date"),
            func.count(EventUserInterested.user_id).label("interested_count")
        ).where(interested_conditions) \
            .group_by(func.date(EventUserInterested.created_at)) \
            .subquery()

        reviews_conditions = and_(
            func.date(EventReview.created_at) >= start_date,
            func.date(EventReview.created_at) <= end_date
        )
        if event_id:
            reviews_conditions = and_(
                reviews_conditions,
                EventReview.event_id == event_id
            )

        reviews_subq = select(
            func.date(EventReview.created_at).label("date"),
            func.count(EventReview.id).label("reviews_count")
        ).where(reviews_conditions) \
            .group_by(func.date(EventReview.created_at)) \
            .subquery()

        views_conditions = and_(
            func.date(View.created_at) >= start_date,
            func.date(View.created_at) <= end_date,
            View.entity_type == "event"
        )
        if event_id:
            views_conditions = and_(
                views_conditions,
                View.entity_id == event_id
            )

        views_subq = (
            select(
                func.date(View.created_at).label("date"),
                func.count(View.id).label("views_count")  # все просмотры
            )
            .where(views_conditions)
            .group_by(func.date(View.created_at))
            .subquery()
        )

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

    async def get_counterparty_stats(
            self,
            counterparty_id: uuid.UUID,
    ):
        query = (
            select(
                func.count(CounterpartyRequest.id).label("reviews_count"),
                func.count(CounterpartyNotificationSubscription.id).label(
                    "notifications_subscriptions_count"
                ),
                func.count(CounterpartyFavoritesRelation.id).label(
                    "favorites_count"),
                func.count(Event.id).label("events_count"),
                func.round(func.avg(Event.rating), 2).label("rating"),
            )
            .select_from(Counterparty)
            .outerjoin(
                CounterpartyRequest,
                and_(
                    CounterpartyRequest.counterparty_id == Counterparty.id,
                    CounterpartyRequest.accepted == True,
                ),
            )
            .outerjoin(
                CounterpartyNotificationSubscription,
                CounterpartyNotificationSubscription.counterparty_id == Counterparty.id,
            )
            .outerjoin(
                CounterpartyFavoritesRelation,
                CounterpartyFavoritesRelation.counterparty_id == Counterparty.id,
            )
            .outerjoin(Event, Event.counterparty_id == Counterparty.id)
            .where(Counterparty.id == counterparty_id)
            .group_by(Counterparty.id)
        )
        result = await self.db.execute(query)
        return result.mappings().first()

    async def get_counterparty_stats_by_period(
        self,
        start_date: date,
        end_date: date,
        counterparty_id: uuid.UUID | None = None
    ) -> list[dict]:
        def date_condition(col): return and_(
            func.date(col) >= start_date,
            func.date(col) <= end_date
        )

        counterparty_condition = Event.counterparty_id == counterparty_id if counterparty_id is not None else True

        approved_counterparty_condition = exists().where(
            and_(
                CounterpartyRequest.counterparty_id == Event.counterparty_id,
                CounterpartyRequest.accepted == True
            )
        )

        event_views_subq = select(
            func.date(View.created_at).label("date"),
            func.count(View.id).label("events_views_count")
        ).where(
            and_(
                date_condition(View.created_at),
                View.entity_type == "event",
                counterparty_condition,
                approved_counterparty_condition
            )
        ).join(
            Event, View.entity_id == Event.id
        ).group_by(
            func.date(View.created_at)
        ).subquery()

        event_favorites_subq = select(
            func.date(EventUserInterested.created_at).label("date"),
            func.count(EventUserInterested.user_id).label(
                "events_favorites_count")
        ).where(
            and_(
                date_condition(EventUserInterested.created_at),
                counterparty_condition,
                approved_counterparty_condition
            )
        ).join(
            Event, EventUserInterested.event_id == Event.id
        ).group_by(
            func.date(EventUserInterested.created_at)
        ).subquery()

        notifications_subq = select(
            func.date(CounterpartyNotificationSubscription.created_at).label(
                "date"),
            func.count(CounterpartyNotificationSubscription.id).label(
                "notifications_subscriptions_count")
        ).where(
            and_(
                date_condition(
                    CounterpartyNotificationSubscription.created_at),
                (CounterpartyNotificationSubscription.counterparty_id ==
                 counterparty_id) if counterparty_id is not None else True,
                approved_counterparty_condition
            )
        ).join(
            Counterparty, CounterpartyNotificationSubscription.counterparty_id == Counterparty.id
        ).group_by(
            func.date(CounterpartyNotificationSubscription.created_at)
        ).subquery()

        counterparty_favorites_subq = select(
            func.date(CounterpartyFavoritesRelation.created_at).label("date"),
            func.count(CounterpartyFavoritesRelation.id).label(
                "counterparty_favorites_count")
        ).where(
            and_(
                date_condition(CounterpartyFavoritesRelation.created_at),
                (CounterpartyFavoritesRelation.counterparty_id ==
                 counterparty_id) if counterparty_id is not None else True,
                approved_counterparty_condition
            )
        ).join(
            Counterparty, CounterpartyFavoritesRelation.counterparty_id == Counterparty.id
        ).group_by(
            func.date(CounterpartyFavoritesRelation.created_at)
        ).subquery()

        profile_views_subq = select(
            func.date(View.created_at).label("date"),
            func.count(View.id).label("counterparty_views_count")
        ).where(
            and_(
                date_condition(View.created_at),
                View.entity_type == "counterparty",
                (View.entity_id == counterparty_id) if counterparty_id is not None else True,
                approved_counterparty_condition
            )
        ).join(
            Counterparty, View.entity_id == Counterparty.id
        ).group_by(
            func.date(View.created_at)
        ).subquery()

        reviews_subq = select(
            func.date(EventReview.created_at).label("date"),
            func.count(EventReview.id).label("reviews_count")
        ).where(
            and_(
                date_condition(EventReview.created_at),
                counterparty_condition,
                approved_counterparty_condition
            )
        ).join(
            Event, EventReview.event_id == Event.id
        ).group_by(
            func.date(EventReview.created_at)
        ).subquery()

        # Генерация ряда дат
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
                func.coalesce(event_views_subq.c.events_views_count,
                              0).label("events_views_count"),
                func.coalesce(event_favorites_subq.c.events_favorites_count, 0).label(
                    "events_favorites_count"),
                func.coalesce(notifications_subq.c.notifications_subscriptions_count, 0).label(
                    "notifications_subscriptions_count"),
                func.coalesce(counterparty_favorites_subq.c.counterparty_favorites_count, 0).label(
                    "counterparty_favorites_count"),
                func.coalesce(profile_views_subq.c.counterparty_views_count, 0).label(
                    "counterparty_views_count"),
                func.coalesce(reviews_subq.c.reviews_count, 0).label(
                    "reviews_count"),
            )
            .select_from(date_series)
            .outerjoin(event_views_subq, date_series.c.date == event_views_subq.c.date)
            .outerjoin(event_favorites_subq, date_series.c.date == event_favorites_subq.c.date)
            .outerjoin(notifications_subq, date_series.c.date == notifications_subq.c.date)
            .outerjoin(counterparty_favorites_subq, date_series.c.date == counterparty_favorites_subq.c.date)
            .outerjoin(profile_views_subq, date_series.c.date == profile_views_subq.c.date)
            .outerjoin(reviews_subq, date_series.c.date == reviews_subq.c.date)
            .order_by(date_series.c.date)
        )

        result = await self.db.execute(query)
        return result.all()

    async def get_counterparties_stats_min_date(
        self,
        counterparty_id: uuid.UUID | None = None
    ) -> date | None:
        min_date_queries = []

        approved_counterparty_condition = exists().where(
            and_(
                CounterpartyRequest.counterparty_id == Event.counterparty_id,
                CounterpartyRequest.accepted == True
            )
        )

        counterparty_condition = Event.counterparty_id == counterparty_id if counterparty_id is not None else True

        event_views_query = select(
            func.min(func.date(View.created_at))
        ).where(
            and_(
                View.entity_type == "event",
                counterparty_condition,
                approved_counterparty_condition
            )
        ).join(
            Event, View.entity_id == Event.id
        )
        min_date_queries.append(event_views_query)

        event_favorites_query = select(
            func.min(func.date(EventUserInterested.created_at))
        ).where(
            and_(
                counterparty_condition,
                approved_counterparty_condition
            )
        ).join(
            Event, EventUserInterested.event_id == Event.id
        )
        min_date_queries.append(event_favorites_query)

        notifications_query = select(
            func.min(func.date(CounterpartyNotificationSubscription.created_at))
        ).where(
            and_(
                (CounterpartyNotificationSubscription.counterparty_id == counterparty_id)
                if counterparty_id is not None else True,
                approved_counterparty_condition
            )
        ).join(
            Counterparty,
            CounterpartyNotificationSubscription.counterparty_id == Counterparty.id
        )
        min_date_queries.append(notifications_query)

        counterparty_favorites_query = select(
            func.min(func.date(CounterpartyFavoritesRelation.created_at))
        ).where(
            and_(
                (CounterpartyFavoritesRelation.counterparty_id == counterparty_id)
                if counterparty_id is not None else True,
                approved_counterparty_condition
            )
        ).join(
            Counterparty,
            CounterpartyFavoritesRelation.counterparty_id == Counterparty.id
        )
        min_date_queries.append(counterparty_favorites_query)

        profile_views_query = select(
            func.min(func.date(View.created_at))
        ).where(
            and_(
                View.entity_type == "counterparty",
                (View.entity_id == counterparty_id) if counterparty_id is not None else True,
                approved_counterparty_condition
            )
        ).join(
            Counterparty,
            View.entity_id == Counterparty.id
        )
        min_date_queries.append(profile_views_query)

        union_query = union(*[q.limit(1) for q in min_date_queries])

        min_dates_result = await self.db.execute(union_query)
        min_dates = [row[0]
                     for row in min_dates_result.all() if row[0] is not None]
        min_date_point = (datetime.now() - timedelta(days=7)).date()
        return min([min(min_dates), min_date_point]) if min_dates else min_date_point

    async def get_statistics(self):
        tags_subquery = select(func.count(Tag.id)).scalar_subquery()

        categories_with_parent_subquery = select(
            func.count(Category.id)
        ).where(
            Category.parent_id.is_not(None)
        ).scalar_subquery()
        spheres_subquery = select(
            func.count(Category.id)
        ).where(
            Category.parent_id.is_(None)
        ).scalar_subquery()

        stmt = select(
            func.sum(
                case((User.role == UserRole.MODERATOR, 1), else_=0)
            ).label("total_moderators"),
            func.sum(
                case((User.role == UserRole.ADMIN, 1), else_=0)
            ).label("total_admins"),
            func.sum(
                case((
                    and_(
                        User.role == UserRole.USER,
                        or_(
                            ~exists().where(VkOauthAccount.user_id == User.id),
                            exists().where(
                                and_(
                                    VkOauthAccount.user_id == User.id,
                                    VkOauthAccount.сreated_at > User.created_at +
                                    timedelta(minutes=1)
                                )
                            )
                        )
                    ), 1),
                    else_=0
                )
            ).label("users_from_email"),
            func.sum(
                case((
                    and_(
                        User.role == UserRole.USER,
                        exists().where(
                            and_(
                                VkOauthAccount.user_id == User.id,
                                VkOauthAccount.сreated_at <= User.created_at +
                                timedelta(minutes=1)
                            )
                        )
                    ), 1),
                    else_=0
                )
            ).label("users_from_social"),
            func.count(
                distinct(
                    case((
                        and_(
                            CounterpartyRequest.counterparty_id.is_not(None),
                            CounterpartyRequest.accepted == True,
                            CounterpartyRequest.counterparty_type == CounterpartyType.IndividualEntrepreneur
                        ),
                        CounterpartyRequest.counterparty_id
                    ))
                )
            ).label("total_individual_entrepreneurs"),
            func.count(
                distinct(
                    case((
                        and_(
                            CounterpartyRequest.counterparty_id.is_not(None),
                            CounterpartyRequest.accepted == True,
                            CounterpartyRequest.counterparty_type == CounterpartyType.LegalEntityAndOrganization
                        ),
                        CounterpartyRequest.counterparty_id
                    ))
                )
            ).label("total_legal_entities"),
            tags_subquery.label("total_tags"),
            categories_with_parent_subquery.label(
                "total_categories"),
            spheres_subquery.label("total_spheres")
        ).select_from(
            User
        ).outerjoin(
            Counterparty, Counterparty.user_id == User.id
        ).outerjoin(
            CounterpartyRequest,
            and_(
                CounterpartyRequest.counterparty_id == Counterparty.id,
                CounterpartyRequest.accepted == True
            )
        )

        result = await self.db.execute(stmt)
        return result.mappings().first()

    async def get_registrations_stats_by_period(
        self,
        start_date: date,
        end_date: date
    ) -> list[dict]:
        def date_condition(col):
            return and_(
                func.date(col) >= start_date,
                func.date(col) <= end_date
            )

        all_registrations_subq = select(
            func.date(EventRegistration.created_at).label("date"),
            func.count(EventRegistration.id).label("registrations_count")
        ).where(
            date_condition(EventRegistration.created_at)
        ).group_by(
            func.date(EventRegistration.created_at)
        ).subquery()

        accepted_registrations_subq = select(
            func.date(EventRegistration.updated_at).label("date"),
            func.count(EventRegistration.id).label(
                "accepted_registrations_count")
        ).where(
            and_(
                date_condition(EventRegistration.updated_at),
                EventRegistration.status == EventRegistrationStatus.ACCEPTED,
                EventRegistration.updated_at != None
            )
        ).group_by(
            func.date(EventRegistration.updated_at)
        ).subquery()

        rejected_registrations_subq = select(
            func.date(EventRegistration.updated_at).label("date"),
            func.count(EventRegistration.id).label(
                "rejected_registrations_count")
        ).where(
            and_(
                date_condition(EventRegistration.updated_at),
                EventRegistration.status == EventRegistrationStatus.REJECTED,
                EventRegistration.updated_at != None
            )
        ).group_by(
            func.date(EventRegistration.updated_at)
        ).subquery()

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
                func.coalesce(all_registrations_subq.c.registrations_count, 0).label(
                    "registrations_count"),
                func.coalesce(accepted_registrations_subq.c.accepted_registrations_count, 0).label(
                    "accepted_registrations_count"),
                func.coalesce(rejected_registrations_subq.c.rejected_registrations_count, 0).label(
                    "rejected_registrations_count"),
            )
            .select_from(date_series)
            .outerjoin(all_registrations_subq, date_series.c.date == all_registrations_subq.c.date)
            .outerjoin(accepted_registrations_subq, date_series.c.date == accepted_registrations_subq.c.date)
            .outerjoin(rejected_registrations_subq, date_series.c.date == rejected_registrations_subq.c.date)
            .order_by(date_series.c.date)
        )

        result = await self.db.execute(query)
        return result.all()

    async def get_registrations_stats_min_date(
        self
    ) -> date:

        min_date_registrations_query = select(
            func.min(func.date(EventRegistration.created_at))
        )
        return (await self.db.execute(min_date_registrations_query)).scalar() or (datetime.now() - timedelta(days=7)).date()

    async def get_auth_stats_by_period(
        self,
        start_date: date,
        end_date: date
    ) -> list[dict]:
        def date_condition(col):
            return and_(
                func.date(col) >= start_date,
                func.date(col) <= end_date
            )

        email_registrations_subq = select(
            func.date(User.created_at).label("date"),
            func.count(User.id).label("registered_from_email")
        ).where(
            and_(
                date_condition(User.created_at),
                or_(
                    ~exists().where(VkOauthAccount.user_id == User.id),
                    exists().where(
                        and_(
                            VkOauthAccount.user_id == User.id,
                            VkOauthAccount.сreated_at > User.created_at +
                            timedelta(minutes=1)
                        )
                    )
                )
            )
        ).group_by(
            func.date(User.created_at)
        ).subquery()

        social_registrations_subq = select(
            func.date(User.created_at).label("date"),
            func.count(User.id).label("registered_from_social")
        ).where(
            and_(
                date_condition(User.created_at),
                exists().where(
                    and_(
                        VkOauthAccount.user_id == User.id,
                        VkOauthAccount.сreated_at <= User.created_at +
                        timedelta(minutes=1)
                    )
                )
            )
        ).group_by(
            func.date(User.created_at)
        ).subquery()

        fingerprint_bans_subq = select(
            func.date(FingerprintBlock.expiration_date).label("date"),
            func.count(FingerprintBlock.id).label("fingerprint_bans_count")
        ).where(
            date_condition(FingerprintBlock.expiration_date)
        ).group_by(
            func.date(FingerprintBlock.expiration_date)
        ).subquery()
        user_bans_subq = select(
            func.date(LoginBlock.expiration_date).label("date"),
            func.count(LoginBlock.id).label("user_bans_count")
        ).where(
            date_condition(LoginBlock.expiration_date)
        ).group_by(
            func.date(LoginBlock.expiration_date)
        ).subquery()

        failed_logins_subq = select(
            func.date(FailedLoginAttempt.created_at).label("date"),
            func.count(FailedLoginAttempt.id).label("failed_login_attempts")
        ).where(
            date_condition(FailedLoginAttempt.created_at)
        ).group_by(
            func.date(FailedLoginAttempt.created_at)
        ).subquery()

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
                func.coalesce(email_registrations_subq.c.registered_from_email, 0).label(
                    "registered_from_email"),
                func.coalesce(social_registrations_subq.c.registered_from_social, 0).label(
                    "registered_from_social"),
                func.coalesce(fingerprint_bans_subq.c.fingerprint_bans_count, 0).label(
                    "fingerprint_bans_count"),
                func.coalesce(user_bans_subq.c.user_bans_count,
                              0).label("user_bans_count"),
                func.coalesce(failed_logins_subq.c.failed_login_attempts, 0).label(
                    "failed_login_attempts"),
            )
            .select_from(date_series)
            .outerjoin(email_registrations_subq, date_series.c.date == email_registrations_subq.c.date)
            .outerjoin(social_registrations_subq, date_series.c.date == social_registrations_subq.c.date)
            .outerjoin(fingerprint_bans_subq, date_series.c.date == fingerprint_bans_subq.c.date)
            .outerjoin(user_bans_subq, date_series.c.date == user_bans_subq.c.date)
            .outerjoin(failed_logins_subq, date_series.c.date == failed_logins_subq.c.date)
            .order_by(date_series.c.date)
        )

        result = await self.db.execute(query)
        return result.all()

    async def get_auth_stats_min_date(self):
        min_date_queries = []

        email_registrations_query = select(
            func.min(func.date(User.created_at))
        ).where(
            or_(
                ~exists().where(VkOauthAccount.user_id == User.id),
                exists().where(
                    and_(
                        VkOauthAccount.user_id == User.id,
                        VkOauthAccount.сreated_at > User.created_at +
                        timedelta(minutes=1)
                    )
                )
            )
        )
        min_date_queries.append(email_registrations_query)

        social_registrations_query = select(
            func.min(func.date(User.created_at))
        ).where(
            exists().where(
                and_(
                    VkOauthAccount.user_id == User.id,
                    VkOauthAccount.сreated_at <= User.created_at +
                    timedelta(minutes=1)
                )
            )
        )
        min_date_queries.append(social_registrations_query)

        fingerprint_bans_query = select(
            func.min(func.date(FingerprintBlock.expiration_date))
        )
        min_date_queries.append(fingerprint_bans_query)

        user_bans_query = select(
            func.min(func.date(LoginBlock.expiration_date))
        )
        min_date_queries.append(user_bans_query)

        failed_logins_query = select(
            func.min(func.date(FailedLoginAttempt.created_at))
        )
        min_date_queries.append(failed_logins_query)

        union_query = union(*[q.limit(1) for q in min_date_queries])

        min_dates_result = await self.db.execute(union_query)
        min_dates = [row[0]
                     for row in min_dates_result.all() if row[0] is not None]
        min_date_point = (datetime.now() - timedelta(days=7)).date()
        return min([min(min_dates), min_date_point]) if min_dates else min_date_point

    async def get_active_events_stats_by_cities(self) -> list[dict]:

        query = (
            select(
                City.id.label("city_id"),
                City.name.label("city_name"),
                func.sum(
                    case((Event.online == True, 1), else_=0)
                ).label("online_events_count"),
                func.sum(
                    case((Event.online == False, 1), else_=0)
                ).label("offline_events_count"),
                func.count(Event.id).label("total_events_count")
            )
            .join(Event, Event.city_id == City.id)
            .where(
                Event.is_passed == False
            )
            .group_by(City.id, City.name)
            .order_by(func.count(Event.id).desc())
        )

        result = await self.db.execute(query)
        return result.mappings().all()
