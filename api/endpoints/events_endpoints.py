from datetime import date, datetime
from typing import List, Literal
from cruds.stats_crud import StatsCRUD
from utilities.views import handle_new_view
from cruds.tags_crud import TagsCRUD
from utilities.cities import city_name_to_coordinates, coordinates_to_city_name, geocoder_yandex_request, prepare_coordinates_to_get_city
from cruds.cities_crud import CitiesCRUD
from utilities.events import set_event_info
from schemas.files import ImageInfo
from schemas.users import UserReadShort
from cruds.events_cruds import EventsCRUD
from schemas.events import CreateEventReview, EventRead, EventReadFull, EventReadWeight, EventSessionCreate, EventSessionRead, EventSessionReadFriends, EventSessionWithStatus, EventStats, EventStatsDay, EventUpdate, InterestedStatus, ReadEventReviewShort
from utilities.files import save_image, validate_content_length
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from core.users_controller import current_user, current_organizer, optional_current_user
from db.session import get_async_session
from cruds.category_crud import CategoriesCRUD
from endpoints.event_experts_endpoints import api_router as event_experts_router
from core.config import settings

api_router = APIRouter(
    prefix="/events", tags=["event"])


@api_router.get('', response_model=List[EventRead])
async def get_events_in_area(
    lower_left_latitude: float = Query(...),
    lower_left_longitude: float = Query(...),
    upper_right_latitude: float = Query(...),
    upper_right_longitude: float = Query(...),
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    events_crud = EventsCRUD(db)
    events = await events_crud.get_events_in_area(
        lower_left_latitude=lower_left_latitude,
        lower_left_longitude=lower_left_longitude,
        upper_right_latitude=upper_right_latitude,
        upper_right_longitude=upper_right_longitude,
    )
    return [await set_event_info(
        db_event=event,
        session=db,
        current_user=current_user,
        schema=EventRead
    ) for event in events]


@api_router.get("/popular", response_model=List[EventRead])
async def get_popular_events_by_city(
    city_id: uuid.UUID = Query(None),
    query_string: str = Query(None),
    db=Depends(get_async_session),
    page: int = Query(1, ge=1),
    current_user: User = Depends(optional_current_user),
):
    """
    Получить популярные события по id города
    """
    cities_crud = CitiesCRUD(db)
    if city_id:
        db_city = await cities_crud.get_city_by_id(city_id)
        if db_city is None:
            raise HTTPException(status_code=404, detail="Город не найден")
    events = await cities_crud.get_popular_events_by_city(
        city_id=city_id,
        query_string=query_string,
        page=page
    )
    return [await set_event_info(
        db_event=event,
        session=db,
        current_user=current_user,
        schema=EventRead
    ) for event in events]


@api_router.get('/interested', response_model=List[EventRead])
async def get_interested_events(
    query_string: str = Query(None),
    page: int = Query(1, ge=1),
    status: Literal["all", "upcoming", "past", "now"] = Query("all"),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    events = await events_crud.get_interested_events(
        user_id=current_user.id,
        page=page,
        query_string=query_string,
        status=status
    )
    return [await set_event_info(
        db_event=event,
        session=db,
        current_user=current_user,
        schema=EventRead
    ) for event in events]


@api_router.get('/recommended', response_model=List[EventReadWeight])
async def get_popular_events(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
    city_id: uuid.UUID = Query(None),
    page: int = Query(1, ge=1),
):
    events_crud = EventsCRUD(db)

    if city_id:
        db_city = await CitiesCRUD(db).get_city_by_id(city_id)
        if db_city is None:
            raise HTTPException(status_code=404, detail="Город не найден")

    events = await events_crud.get_recommended_events(
        user_id=current_user.id,
        city_id=city_id,
        page=page
    )

    events_objects = [await set_event_info(
        db_event=event[0],
        session=db,
        current_user=current_user,
        schema=EventReadWeight
    ) for event in events]
    for index, event in enumerate(events_objects):
        event.weighted_score = events[index][1]
    return events_objects


@api_router.put('/{event_id}', response_model=EventRead)
async def update_event(
    event_id: uuid.UUID,
    event: EventUpdate,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    is_periodic_before = db_event.periodic
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    categories_crud = CategoriesCRUD(db)
    db_category = await categories_crud.get_category_by_id(event.category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    if not db_category.parent_id:
        raise HTTPException(
            status_code=400, detail="Нельзя использовать категорию верхнего уровня")
    cities_crud = CitiesCRUD(db)
    if event.city_id:
        city = await cities_crud.get_city_by_id(event.city_id)
        if not city:
            raise HTTPException(status_code=404, detail="Город не найден")
    elif event.latitude and event.longitude:
        event.city_id = (await prepare_coordinates_to_get_city(
            latitude=event.latitude,
            longitude=event.longitude,
            db=db
        )).id
    tags_ids = []
    all_tags_count = await TagsCRUD(db).all_tags_count()
    if all_tags_count + len(event.tags) > settings.MAX_TAGS:
        raise HTTPException(
            status_code=400, detail="Невозможно создать теги, обратитесь к администратору")
    for tag in event.tags:
        db_tag = await TagsCRUD(db).get_tag_by_name(tag)
        if not db_tag:
            db_tag = await TagsCRUD(db).create_tag(name=tag)
        tags_ids.append(db_tag.id)
    db_event = await events_crud.update_event(
        tags_ids=tags_ids,
        link=event.link,
        event=db_event,
        periodic=event.periodic,
        category_id=event.category_id,
        name=event.name,
        description=event.description,
        start_date=event.start_date,
        end_date=event.end_date,
        online=event.online,
        location=event.location,
        city_id=event.city_id,
        latitude=event.latitude,
        longitude=event.longitude,
        use_marking=event.use_marking
    )
    if current_user.role_equal_or_higher(UserRole.MODERATOR):
        db_event = await events_crud.update_event_order(
            event=db_event,
            order=event.order
        )
    if event.periodic != is_periodic_before:
        sessions = await events_crud.get_event_sessions(
            event_id=db_event.id
        )
        for session in sessions:
            await events_crud.delete(session)
        if not event.periodic:

            await events_crud.create_event_session(
                event_id=db_event.id,
                start_date=db_event.start_date,
                end_date=db_event.end_date
            )
    elif event.periodic == False:
        sessions = await events_crud.get_event_sessions(
            event_id=db_event.id
        )

        if sessions:

            await events_crud.update_event_session(
                event_session=sessions[0],
                start_date=db_event.start_date,
                end_date=db_event.end_date,
            )
    elif event.periodic:
        out_of_range_sessions = await events_crud.get_event_sessions_out_of_range(
            event_id=db_event.id,
            start_date=db_event.start_date,
            end_date=db_event.end_date
        )
        for session in out_of_range_sessions:
            await events_crud.delete(session)

    return await set_event_info(
        db_event=await events_crud.get_event_by_id(
            event_id=db_event.id,
            load_relations=True
        ),
        session=db,
        current_user=current_user,
        schema=EventRead
    )


@api_router.get('/{event_id}', response_model=EventRead)
async def get_event(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    return await set_event_info(
        db_event=db_event,
        session=db,
        current_user=current_user,
        schema=EventRead
    )


@api_router.get('/{event_id}/sessions/count', response_model=int)
async def get_event_sessions_count(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    sessions_count = await events_crud.get_event_sessions_count(
        event_id=event_id
    )
    return sessions_count


@api_router.get('/{event_id}/sessions/out-of-range', response_model=int)
async def get_event_sessions_out_of_range_count(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    period_start: datetime = Query(...),
    period_end: datetime = Query(...),
    current_user: User = Depends(current_organizer)
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    sessions_count = await events_crud.get_event_sessions_out_of_range_count(
        event_id=event_id,
        start_date=period_start.replace(tzinfo=None),
        end_date=period_end.replace(tzinfo=None)
    )
    return sessions_count


@api_router.get('/{event_id}/sessions', response_model=List[EventSessionWithStatus])
async def get_event_sessions(
    event_id: uuid.UUID,
    filter_past: bool = Query(
        False, description="Фильтровать прошедшие сессии"),
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    sessions = await events_crud.get_event_sessions(
        event_id=event_id,
        filter_past=filter_past
    )
    sessions_objects = []
    for session in sessions:
        session_object = EventSessionWithStatus.model_validate(
            session)
        if current_user:
            session_object.status = await events_crud.get_event_session_registration_status(
                session_id=session.id,
                user_id=current_user.id
            )
        sessions_objects.append(session_object)
    return sessions_objects


@api_router.post('/{event_id}/sessions', response_model=EventSessionRead)
async def create_event_session(
    event_id: uuid.UUID,
    session: EventSessionCreate,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    session.start_date = session.start_date.replace(tzinfo=None)
    session.end_date = session.end_date.replace(tzinfo=None)
    if session.start_date < db_event.start_date or session.end_date > db_event.end_date:
        raise HTTPException(
            status_code=400, detail="Сессия должна быть в пределах периода мероприятия")
    if session.start_date >= session.end_date:
        raise HTTPException(
            status_code=400, detail="Дата начала сессии должна быть меньше даты окончания")
    db_session = await events_crud.create_event_session(
        event_id=event_id,
        start_date=session.start_date,
        end_date=session.end_date
    )
    return await events_crud.get_event_session_by_id(
        event_session_id=db_session.id
    )


@api_router.get('/{event_id}/full', response_model=EventReadFull)
async def get_event_full(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    return await set_event_info(
        db_event=db_event,
        session=db,
        current_user=current_user,
        schema=EventReadFull
    )


@api_router.post('/{event_id}/image', response_model=ImageInfo, dependencies=[Depends(validate_content_length(mb_size=10))])
async def update_event_image(
    event_id: uuid.UUID,
    image: UploadFile = File(...),
    is_detail: bool = Query(False, description="Детальное изображение"),
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    image = await save_image(
        db=db,
        upload_file=image,
        resize_image_options=(1000, 1000),
    )
    if is_detail:
        await events_crud.update_detail_image(
            event=db_event,
            detail_image_id=image.id
        )
    else:
        await events_crud.update_preview_image(
            event=db_event,
            preview_image_id=image.id
        )
    return image


@api_router.delete('/{event_id}/detail-image', status_code=204)
async def delete_event_detail_image(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    await events_crud.delete_detail_image(db_event)


@api_router.put('/{event_id}/interested', response_model=InterestedStatus)
async def set_interested_status(
    event_id: uuid.UUID,
    interested: bool = Query(..., description="Интерес к мероприятию"),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")

    relation = await events_crud.get_interested_event_relation(
        event_id=event_id,
        user_id=current_user.id
    )
    if interested:
        if not relation:
            relation = await events_crud.create_interested_event_relation(
                event_id=event_id,
                user_id=current_user.id
            )

        return InterestedStatus(interested=True)
    else:
        if relation:
            await events_crud.delete(relation)

        return InterestedStatus(interested=False)


@api_router.get('/{event_id}/interested/users-public', response_model=List[UserReadShort])
async def get_interested_users(
    event_id: uuid.UUID,
    query_string: str = Query(None),
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    interested_users = await events_crud.get_public_interested_users(
        event_id=event_id,
        page=page,
        query_string=query_string

    )
    return interested_users


@api_router.delete('/{event_id}', status_code=204)
async def delete_event(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    await events_crud.delete(db_event)


@api_router.post('/{event_id}/reviews', response_model=ReadEventReviewShort)
async def create_event_review(
    event_id: uuid.UUID,
    reviewData: CreateEventReview,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    has_review = await events_crud.user_has_event_review(
        event_id=event_id,
        user_id=current_user.id
    )
    if has_review:
        raise HTTPException(
            status_code=400, detail="Вы уже оставляли отзыв на это мероприятие")
    db_review = await events_crud.create_event_review(
        event_id=event_id,
        user_id=current_user.id,
        text=reviewData.text,
        rating=reviewData.rating
    )
    return await events_crud.get_event_review_by_id(
        event_review_id=db_review.id
    )


@api_router.get('/{event_id}/reviews/my', response_model=ReadEventReviewShort | None)
async def get_my_event_review(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    review = await events_crud.get_user_event_review(
        event_id=event_id,
        user_id=current_user.id
    )
    return review


@api_router.get('/{event_id}/reviews', response_model=List[ReadEventReviewShort])
async def get_event_reviews(
    event_id: uuid.UUID,
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    reviews = await events_crud.get_event_reviews(
        event_id=event_id,
        page=page
    )
    return reviews


@api_router.get('/{event_id}/registrations/friends/count', response_model=int)
async def get_event_registrations_friends_count(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    count = await events_crud.get_event_registrations_friends_count(
        event_id=event_id,
        user_id=current_user.id
    )
    return count


@api_router.get('/{event_id}/sessions/friends', response_model=List[EventSessionReadFriends])
async def get_event_registrations_friends(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    sessions = await events_crud.get_event_sessions_with_friends(
        event_id=event_id,
        user_id=current_user.id
    )
    sessions_objects = []
    for session in sessions:
        session_object = EventSessionReadFriends.model_validate(
            session)
        session_object.friends = [UserReadShort.model_validate(
            user) for user in (await events_crud.get_event_session_friends(
                session_id=session.id,
                user_id=current_user.id
            ))]
        sessions_objects.append(session_object)
    return sessions_objects


@api_router.post('/{event_id}/views')
async def create_event_view(
    event_id: uuid.UUID,
    request: Request,
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    await handle_new_view(
        db_session=db,
        user_id=current_user.id if current_user else None,
        entity_id=db_event.id,
        entity_type="event",
        request=request
    )


@api_router.get('/{event_id}/stats/period', response_model=List[EventStatsDay])
async def get_event_stats_by_period(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
    period_start: date = Query(...),
    period_end: date = Query(...),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    days = await StatsCRUD(db).get_event_stats_by_period(
        event_id=event_id,
        start_date=period_start,
        end_date=period_end
    )
    return days


@api_router.get('/{event_id}/stats/period/min-date', response_model=date)
async def get_event_stats_min_date(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    min_date = await StatsCRUD(db).get_event_stats_min_date(
        event_id=event_id,
    )
    return min_date


@api_router.get('/{event_id}/stats', response_model=EventStats)
async def get_event_total_stats(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),

):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    days = await StatsCRUD(db).get_event_total_stats(
        event_id=event_id
    )
    return days


@api_router.get('/{event_id}/can-edit', response_model=bool)
async def can_edit_event(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        return False
    return True


@api_router.get('/{event_id}/similar', response_model=List[EventRead])
async def get_similar_events(
    event_id: uuid.UUID,
    city_id: uuid.UUID = Query(None),
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    similar_events = await events_crud.get_similar_events_by_tags(
        event_id=event_id,
        city_id=city_id,
    )
    return [await set_event_info(
        db_event=event,
        session=db,
        current_user=current_user,
        schema=EventRead
    ) for event in similar_events]
api_router.include_router(event_experts_router)
