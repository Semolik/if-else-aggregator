from typing import List, Literal
from endpoints.users_endpoints import build_friend_object
from schemas.users import EventUser, UserReadShort
from cruds.events_cruds import EventsCRUD
from schemas.events import EventRegistration
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from core.users_controller import current_user, current_organizer, optional_current_user
from db.session import get_async_session
from models.events_models import EventRegistrationStatus


api_router = APIRouter(prefix="/{event_id}/users")


@api_router.get('', response_model=List[EventRegistration])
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


@api_router.post('', status_code=204)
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


@api_router.put("/{user_id}", response_model=EventRegistration)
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


@api_router.delete('/{user_id}', status_code=204)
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


@api_router.get('/accepted/public', response_model=List[UserReadShort])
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


@api_router.get('/accepted/friends', response_model=List[EventUser])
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
