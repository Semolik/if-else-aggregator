from datetime import datetime
from typing import List, Literal
from endpoints.users_endpoints import build_friend_object
from schemas.users import EventUser, UserReadShort
from cruds.tags_crud import TagsCRUD
from utilities.cities import city_name_to_coordinates, coordinates_to_city_name
from cruds.cities_crud import CitiesCRUD
from utilities.events import set_event_info
from schemas.files import ImageInfo
from cruds.events_cruds import EventsCRUD
from schemas.events import CreateEventReview, EventRead, EventReadFull, EventRegistration, EventRegistrationWithEvent, EventUpdate, InterestedStatus, ReadEventReviewShort
from utilities.files import save_image, validate_content_length
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from core.users_controller import current_user, current_organizer, optional_current_user
from db.session import get_async_session
from cruds.category_crud import CategoriesCRUD
from models.events_models import EventRegistrationStatus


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


@api_router.get('/registrations', response_model=List[EventRegistrationWithEvent])
async def get_user_events_registrations(
    query_string: str = Query(None),
    status: Literal["all", "upcoming", "past", "now"] = Query("all"),
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    registrations = await events_crud.get_user_events_registrations(
        user_id=current_user.id,
        page=page,
        query_string=query_string,
        status=status
    )
    return registrations


@api_router.put('/{event_id}', response_model=EventRead)
async def update_event(
    event_id: uuid.UUID,
    event: EventUpdate,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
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
        found_city_name = coordinates_to_city_name(
            event.latitude,
            event.longitude
        )
        if found_city_name:
            city = await cities_crud.get_city_by_name(found_city_name)
            if city:
                event.city_id = city.id
            else:
                info = city_name_to_coordinates(
                    found_city_name)
                if info:
                    city = await cities_crud.create_city(
                        name=found_city_name,
                        latitude=info[0].latitude,
                        longitude=info[0].longitude
                    )
                    event.city_id = city.id
    tags_ids = []
    for tag in event.tags:
        db_tag = await TagsCRUD(db).get_tag_by_name(tag)
        if not db_tag:
            db_tag = await TagsCRUD(db).create_tag(name=tag)
        tags_ids.append(db_tag.id)
    await events_crud.update_event(
        tags_ids=tags_ids,
        link=event.link,
        event=db_event,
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
    )
    return db_event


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


@api_router.get('/{event_id}/users', response_model=List[EventRegistration])
async def get_event_users(
    event_id: uuid.UUID,
    query_string: str = Query(None),
    status: Literal["all", *
                    [e.value for e in EventRegistrationStatus]] = Query("all"),  # type: ignore
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    users = await events_crud.get_event_users(
        query_string=query_string,
        status=status,
        event_id=event_id,
        page=page
    )
    return users


@api_router.post('/{event_id}/users', status_code=204)
async def register_to_event(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.is_passed:
        raise HTTPException(status_code=400, detail="Мероприятие уже прошло")
    db_registration = await events_crud.get_event_registration(
        event_id=event_id,
        user_id=current_user.id
    )
    if db_registration:
        raise HTTPException(
            status_code=400, detail="Вы уже зарегистрированы на это мероприятие")
    await events_crud.create_event_registration(
        event_id=event_id,
        user_id=current_user.id
    )


@api_router.put("/{event_id}/users/{user_id}", response_model=EventRegistration)
async def update_event_user_status(
    event_id: uuid.UUID,
    user_id: uuid.UUID,
    status: EventRegistrationStatus,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    event_registration = await events_crud.get_event_registration(
        event_id=event_id,
        user_id=user_id
    )
    if not event_registration:
        raise HTTPException(
            status_code=404, detail="Регистрация не найдена")
    await events_crud.update_event_registration(
        event_registration=event_registration,
        status=status
    )
    return event_registration


@api_router.delete('/{event_id}/users/{user_id}', status_code=204)
async def delete_event_user(
    event_id: uuid.UUID,
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    if user_id != current_user.id:
        db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
        if not db_event:
            raise HTTPException(
                status_code=404, detail="Мероприятие не найдено")
        if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
            raise HTTPException(status_code=403, detail="Нет доступа")
    event_registration = await events_crud.get_event_registration(
        event_id=event_id,
        user_id=user_id
    )
    if not event_registration:
        raise HTTPException(
            status_code=404, detail="Регистрация не найдена")
    await events_crud.delete(event_registration)


@api_router.get('/{event_id}/users/accepted/public', response_model=List[UserReadShort])
async def get_even_public_users(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    query_string: str = Query(None),
    page: int = Query(1, ge=1),
    current_user: User = Depends(optional_current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    public_users = await events_crud.get_event_public_users(
        event_id=event_id,
        query_string=query_string,
        page=page
    )
    return [await build_friend_object(user=user, current_user=current_user, db=db) for user in public_users]


@api_router.get('/{event_id}/users/accepted/friends', response_model=List[EventUser])
async def get_event_friends(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    users = await events_crud.get_event_friends(
        event_id=event_id,
        user_id=current_user.id
    )
    return users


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
    """
    Установить статус интереса к мероприятию и/или отметить как посещенное.

    - Если interested=True: добавить в список желаемых
    - Если interested=False: удалить из списка желаемых
    """
    events_crud = EventsCRUD(db)

    # Проверяем существование мероприятия
    event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")

    # Получаем существующую связь (если есть)
    relation = await events_crud.get_interested_event_relation(
        event_id=event_id,
        user_id=current_user.id
    )

    # Обработка логики добавления/удаления из списка желаемого
    if interested:
        if not relation:
            relation = await events_crud.create_interested_event_relation(
                event_id=event_id,
                user_id=current_user.id
            )

        return InterestedStatus(interested=True)
    else:
        # Если пользователь больше не заинтересован, удаляем связь
        if relation:
            await events_crud.delete(relation)

        return InterestedStatus(interested=False)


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


@api_router.get('/{event_id}/reviews', response_model=List[ReadEventReviewShort])
async def get_event_reviews(
    event_id: uuid.UUID,
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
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
