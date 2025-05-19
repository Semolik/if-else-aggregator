from datetime import date, time
from typing import List, Literal
from pydantic import BaseModel
from cruds.stats_crud import StatsCRUD
from utilities.views import handle_new_view
from utilities.html import get_html_link
from cruds.notifications_crud import NotificationsCRUD
from utilities.counterparties import set_counterparty_favorite_status
from cruds.tags_crud import TagsCRUD
from utilities.cities import city_name_to_coordinates, coordinates_to_city_name, prepare_coordinates_to_get_city
from cruds.cities_crud import CitiesCRUD
from cruds.events_cruds import EventsCRUD
from schemas.events import CityRead, EventRead, EventCreate, EventReadFull, InterestedStatus
from cruds.users_crud import UsersCRUD
from utilities.files import save_image
from utilities.events import get_event_link, set_event_info
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, Form
from schemas.counterparties import CounterpartyContactRead, CounterpartyContactsFields, CounterpartyInfo,  CounterpartyRequestRead, Counterparty
from schemas.statistics import CounterpartyStats, CounterpartyStatsDay
from core.users_controller import current_admin, current_moderator, current_user, current_organizer, optional_current_user
from db.session import get_async_session
from cruds.counterparties_crud import CounterpartiesCRUD
from cruds.category_crud import CategoriesCRUD
api_router = APIRouter(prefix="/counterparties", tags=["counterparties"])


@api_router.get('/my', response_model=List[Counterparty])
async def get_my_counterparties(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_counterparties(user_id=current_user.id)


@api_router.get('/my/accepted', response_model=List[Counterparty])
async def get_my_accepted_counterparties(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_counterparties(user_id=current_user.id, accepted=True)


@api_router.get('/favorites', response_model=List[CounterpartyInfo])
async def get_favorite_counterparties(
    query: str = Query(None),
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    counterparties = await counterparties_crud.get_favorite_counterparties(
        user_id=current_user.id, page=page, query_string=query)
    return [
        await set_counterparty_favorite_status(
            db_counterparty=counterparty,
            session=db,
            current_user=current_user,
        )
        for counterparty in counterparties]


@api_router.get('/favorites/events', response_model=List[EventRead])
async def get_favorite_counterparties_events(
    query: str = Query(None),
    page: int = Query(1, ge=1),
    status: Literal["all", "upcoming", "past", "now"] = Query("all"),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    events = await counterparties_crud.get_favorite_counterparties_events(
        user_id=current_user.id, page=page, query_string=query, status=status)
    return [
        await set_event_info(
            db_event=event,
            session=db,
            current_user=current_user,
            schema=EventRead
        )
        for event in events]


@api_router.put("/{counterparty_id}/favorite-status", response_model=bool)
async def set_favorite_status(
    counterparty_id: uuid.UUID,
    status: bool = Query(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if not db_counterparty.last_accepted_request:
        raise HTTPException(status_code=403, detail="Контрагент не принят")
    favorite_relation = await counterparties_crud.get_counterparty_favorites_relation(
        user_id=current_user.id, counterparty_id=counterparty_id)
    if not status and favorite_relation:
        await counterparties_crud.delete(favorite_relation)
    elif status and not favorite_relation:
        await counterparties_crud.create_counterparty_favorites_relation(
            user_id=current_user.id, counterparty_id=counterparty_id)
    return status


@api_router.put("/{counterparty_id}/contacts", response_model=CounterpartyContactRead)
async def update_counterparty_contacts(
    counterparty_id: uuid.UUID,
    contacts: CounterpartyContactsFields,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    counterparty_contacts = await counterparties_crud.get_counterparty_contacts(counterparty_id)
    if not counterparty_contacts:
        raise HTTPException(status_code=404, detail="Контакты не найдены")
    db_counterparty_contacts = await counterparties_crud.update_counterparty_contacts(
        counterparty_contacts=counterparty_contacts,
        description=contacts.description,
        phone=contacts.phone,
        email=contacts.email,
        website=contacts.website,
        telegram=contacts.telegram,
        vk=contacts.vk,
        whatsapp=contacts.whatsapp,
        ok=contacts.ok,
    )
    return db_counterparty_contacts


@api_router.get("/{counterparty_id}/requests", response_model=List[CounterpartyRequestRead])
async def get_counterparties(
    db=Depends(get_async_session),
    page: int = Query(1, ge=1),
    current_user: User = Depends(current_moderator),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_counterparties_requests(page=page)


@api_router.get("/subscriptions", response_model=List[Counterparty])
async def get_counterparty_subscriptions(
    db=Depends(get_async_session),
    query: str = Query(None),
    page: int = Query(1, ge=1),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_subscribed_counterparties(user_id=current_user.id, page=page, query_string=query)


@api_router.get("/{id}", response_model=CounterpartyInfo)
async def get_counterparty(
    id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if not db_counterparty.last_accepted_request:
        raise HTTPException(status_code=403, detail="Контрагент не принят")
    return await set_counterparty_favorite_status(
        db_counterparty=db_counterparty,
        session=db,
        current_user=current_user,
    )


@api_router.post('/{id}/views')
async def create_counterparty_view(
    id: uuid.UUID,
    request: Request,
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if not db_counterparty.last_accepted_request:
        raise HTTPException(status_code=403, detail="Контрагент не принят")
    await handle_new_view(
        db_session=db,
        user_id=current_user.id if current_user else None,
        entity_id=id,
        entity_type="counterparty",
        request=request
    )


@api_router.get("/{id}/full-info", response_model=Counterparty)
async def get_counterparty_full_info(
    id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    return db_counterparty


@api_router.post("/{counterparty_id}/events", response_model=EventRead)
async def create_event(
    counterparty_id: uuid.UUID,
    event: str = Form(...),
    preview_image: UploadFile = File(...),
    detail_image: UploadFile = File(None),
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    event: EventCreate
    try:
        event = EventCreate.model_validate_json(event)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=f"Ошибка валидации: {e}")
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    categories_crud = CategoriesCRUD(db)
    db_category = await categories_crud.get_category_by_id(event.category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    if not db_category.parent_id:
        raise HTTPException(
            status_code=400, detail="Нельзя использовать категорию верхнего уровня")
    cities_crud = CitiesCRUD(db)
    city_id = event.city_id
    if city_id:
        city = await cities_crud.get_city_by_id(city_id)
        if not city:
            raise HTTPException(status_code=404, detail="Город не найден")
    elif event.latitude and event.longitude:
        city_id = (await prepare_coordinates_to_get_city(
            latitude=event.latitude,
            longitude=event.longitude,
            db=db
        )).id

    preview_image_id = (await save_image(
        db=db,
        upload_file=preview_image,
        detail_error_message="Превью изображение повреждено",
    )).id
    detail_image_id = (await save_image(
        db=db,
        upload_file=detail_image,
        detail_error_message="Детальное изображение повреждено",
        resize_image_options=(2000, 2000)
    )).id if detail_image else None
    tags_ids = []
    for tag in event.tags:
        db_tag = await TagsCRUD(db).get_tag_by_name(tag)
        if not db_tag:
            db_tag = await TagsCRUD(db).create_tag(name=tag)
        tags_ids.append(db_tag.id)
    event_crud = EventsCRUD(db)
    db_event = await event_crud.create_event(
        name=event.name,
        link=event.link,
        detail_image_id=detail_image_id,
        preview_image_id=preview_image_id,
        description=event.description,
        counterparty_id=counterparty_id,
        start_date=event.start_date,
        end_date=event.end_date,
        online=event.online,
        location=event.location,
        latitude=event.latitude,
        longitude=event.longitude,
        use_marking=event.use_marking,
        category_id=event.category_id,
        city_id=city_id,
        periodic=event.periodic,
        tags_ids=tags_ids,
        order=event.order if current_user.role_equal_or_higher(
            UserRole.MODERATOR) else 0,
    )
    if not event.periodic:
        await event_crud.create_event_session(
            event_id=db_event.id,
            start_date=db_event.start_date,
            end_date=db_event.end_date,
        )
    subscriptions = await counterparties_crud.get_counterparty_notification_subscriptions(
        counterparty_id=counterparty_id)
    for subscription in subscriptions:
        html = f"Новое мероприятие {get_html_link(text=db_event.name,href=get_event_link(event_id=db_event.id))}" + \
            f" у организатора {db_counterparty.last_accepted_request.name}"
        await NotificationsCRUD(db).create_notification(
            user_id=subscription.user_id,
            text=html,
        )
    return await event_crud.get_event_by_id(db_event.id, load_relations=True)


@api_router.get("/{counterparty_id}/events", response_model=List[EventRead | EventReadFull])
async def get_events(
    counterparty_id: uuid.UUID,
    page: int = Query(1, ge=1),
    query: str = Query(None),
    status: Literal["all", "upcoming", "past", "now"] = Query("all"),
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if not db_counterparty.last_accepted_request:
        raise HTTPException(status_code=403, detail="Контрагент не принят")
    events = await counterparties_crud.get_counterparty_events(
        counterparty_id=counterparty_id, page=page, query_string=query, status=status)
    is_organizer = db_counterparty.user_id == current_user.id if current_user else None
    return [
        await set_event_info(
            db_event=event,
            session=db,
            current_user=current_user,
            schema=EventReadFull if is_organizer else EventRead
        )
        for event in events]


@api_router.get("/{counterparty_id}/most-popular-city", response_model=CityRead)
async def get_most_popular_city(
    counterparty_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    most_popular_city = await counterparties_crud.get_most_popular_counterparty_events_city(counterparty_id)
    if not most_popular_city:
        raise HTTPException(status_code=404, detail="Город не найден")
    return most_popular_city


@api_router.delete('/{counterparty_id}', status_code=204)
async def delete_counterparty(
    counterparty_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    await counterparties_crud.delete(db_counterparty)
    has_accepted_counterparties = bool(
        await counterparties_crud.get_last_accepted_request(user_id=db_counterparty.user_id)
    )
    if not has_accepted_counterparties and db_counterparty.user.role == UserRole.ORGANIZER:
        await UsersCRUD(db).update_user_role(
            user=db_counterparty.user,
            role=UserRole.USER
        )


@api_router.put("/{counterparty_id}/subscribe", response_model=bool)
async def update_counterparty_subscription_status(
    counterparty_id: uuid.UUID,
    status: bool = Query(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if not db_counterparty.last_accepted_request:
        raise HTTPException(status_code=403, detail="Контрагент не принят")
    subscription_relation = await counterparties_crud.get_counterparty_notification_subscription(
        user_id=current_user.id, counterparty_id=counterparty_id)
    if not status and subscription_relation:
        await counterparties_crud.delete(subscription_relation)
    elif status and not subscription_relation:
        await counterparties_crud.create_counterparty_notification_subscription(
            user_id=current_user.id, counterparty_id=counterparty_id)
    return status


@api_router.get("/{id}/stats", response_model=CounterpartyStats)
async def get_counterparty_stats(
    id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    return await StatsCRUD(db).get_counterparty_stats(counterparty_id=id)


@api_router.get("/{id}/stats/period/min-date", response_model=date)
async def get_counterparty_min_date(
    id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    return await StatsCRUD(db).get_counterparties_stats_min_date(counterparty_id=id)


@api_router.get("/{id}/stats/period", response_model=List[CounterpartyStatsDay])
async def get_counterparty_stats_period(
    id: uuid.UUID,
    start_date: date,
    end_date: date,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    return await StatsCRUD(db).get_counterparty_stats_by_period(counterparty_id=id, start_date=start_date, end_date=end_date)
