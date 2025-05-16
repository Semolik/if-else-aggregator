from typing import List, Literal
from utilities.events import set_event_info
from cruds.notifications_crud import NotificationsCRUD
from models.events_models import EventRegistrationStatus, event_registration_statuses_messages
from cruds.events_cruds import EventsCRUD
from schemas.events import EventSessionRegistration, EventSessionRegistrationFull
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from core.users_controller import current_user,  current_organizer
from db.session import get_async_session
api_router = APIRouter(
    prefix="/events/sessions/registrations", tags=["events_sessions_registrations"])


@api_router.get('/me', response_model=List[EventSessionRegistrationFull])
async def get_me_events_sessions_registrations(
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
    registrations_objects = [EventSessionRegistrationFull.model_validate(
        registration) for registration in registrations]
    for index, registration in enumerate(registrations):
        registrations_objects[index].session.event = await set_event_info(
            db_event=registration.session.event,
            session=db,
            current_user=current_user,
        )

    return registrations_objects


@api_router.put('/{registration_id}', response_model=EventSessionRegistration)
async def update_event_session_registration(
    registration_id: uuid.UUID,
    status: EventRegistrationStatus,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    event_registration = await events_crud.get_event_registration_by_id(
        event_registration_id=registration_id
    )
    if not event_registration:
        raise HTTPException(status_code=404, detail="Регистрация не найдена")
    if event_registration.session.event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    if event_registration.status != status:
        await NotificationsCRUD(db).create_notification(
            user_id=event_registration.user_id,
            text=f"Статус вашей регистрации на мероприятие {event_registration.session.event.name}" +
            (f" проходящего {event_registration.session.start_date.strftime('%d.%m.%Y в %H:%M')}" if event_registration.session.event.periodic else "") +
            f" изменен на {event_registration_statuses_messages[status.value]}"
        )
    updated_registration = await events_crud.update_event_registration(
        event_registration=event_registration,
        status=status
    )
    return updated_registration


@api_router.delete('/{registration_id}', status_code=204)
async def delete_event_session_registration(
    registration_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    event_registration = await events_crud.get_event_registration_by_id(
        event_registration_id=registration_id
    )
    if not event_registration:
        raise HTTPException(status_code=404, detail="Регистрация не найдена")
    if event_registration.user_id != current_user.id and event_registration.session.event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    await events_crud.delete(event_registration)
