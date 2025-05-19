from datetime import datetime
from typing import List, Literal
from utilities.events import get_event_link, get_session_link
from cruds.notifications_crud import NotificationsCRUD
from schemas.users import UserReadShort, UserReadShortRegistration
from endpoints.events_invitations_endpoints import build_event_invitation_object
from cruds.users_crud import UsersCRUD
from schemas.events_invitations import EventInvitationRead
from models.events_models import EventRegistrationStatus
from cruds.events_cruds import EventsCRUD
from schemas.events import EventSessionRead, EventSessionRegistration, EventSessionRegistrationFull, EventSessionStats, EventSessionUpdate, EventSessionWithStatus
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from core.users_controller import current_user, optional_current_user, current_organizer
from db.session import get_async_session
from utilities.html import get_html_link
api_router = APIRouter(
    prefix="/events/sessions", tags=["events_sessions"])


@api_router.get('/{session_id}', response_model=EventSessionWithStatus)
async def get_event_session(
    session_id: uuid.UUID,
    session=Depends(get_async_session),
    current_user: User = Depends(optional_current_user)
):
    events_crud = EventsCRUD(session)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    event_session_object = EventSessionWithStatus.model_validate(event_session)
    if current_user:
        event_session_object.status = await events_crud.get_event_session_registration_status(
            session_id=session_id,
            user_id=current_user.id
        )
    return event_session_object


@api_router.put('/{session_id}', response_model=EventSessionRead)
async def update_event_session(
    session_id: uuid.UUID,
    session_data: EventSessionUpdate,
    session=Depends(get_async_session),
    current_user: User = Depends(current_organizer)
):
    events_crud = EventsCRUD(session)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой сессии")

    updated_session = await events_crud.update_event_session(
        event_session=event_session,
        start_date=session_data.start_date.replace(tzinfo=None),
        end_date=session_data.end_date.replace(tzinfo=None),
        registration_closed=session_data.registration_closed
    )
    return updated_session


@api_router.delete('/{session_id}', status_code=204)
async def delete_event_session(
    session_id: uuid.UUID,
    session=Depends(get_async_session),
    current_user: User = Depends(current_organizer)
):
    events_crud = EventsCRUD(session)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой сессии")
    sessions_count = await events_crud.get_event_sessions_count(
        event_id=event_session.event_id
    )
    if sessions_count == 1:
        event = await events_crud.get_event_by_id(
            event_id=event_session.event_id
        )
        if not event.periodic:
            raise HTTPException(
                status_code=400, detail="Нельзя удалить единственную сессию непериодического мероприятия")
    await events_crud.delete(event_session)


@api_router.get('/{session_id}/stats', response_model=EventSessionStats)
async def get_event_session_registration_stats(
    session_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой сессии")
    stats = await events_crud.get_event_session_stats(
        session_id=session_id
    )
    return stats


@api_router.post("/{session_id}/invitations", response_model=EventInvitationRead)
async def create_event_invitation(
    session_id: uuid.UUID,
    to_user_id: uuid.UUID,
    current_user: User = Depends(current_user),
    db=Depends(get_async_session)
):
    users_crud = UsersCRUD(db)
    user = await users_crud.get_user_by_id(to_user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if user.id == current_user.id:
        raise HTTPException(
            status_code=400, detail="Нельзя пригласить самого себя")
    friend_relation = await users_crud.get_friend_relation(
        user_id=current_user.id,
        friend_user_id=to_user_id
    )
    if not friend_relation or not friend_relation.accepted:
        raise HTTPException(
            status_code=400, detail="Пользователь не является вашим другом")
    events_crud = EventsCRUD(db)
    session = await events_crud.get_event_session_by_id(session_id)
    if not session:
        raise HTTPException(
            status_code=404, detail="Сессия мероприятия не найдена")
    if session.start_date < datetime.now():
        raise HTTPException(
            status_code=400, detail="Нельзя пригласить на прошедшую сессию мероприятия")
    event_invitation = await events_crud.get_event_invitation_by_from_and_to_user(
        from_user_id=current_user.id,
        to_user_id=to_user_id,
        session_id=session_id
    )
    if event_invitation:
        raise HTTPException(
            status_code=400, detail="Приглашение уже отправлено")
    await NotificationsCRUD(db).create_notification(
        user_id=to_user_id,
        text=f"Пользователь {current_user.name} пригласил вас на "+get_html_link(
            text=f"мероприятие {session.event.name}", href=get_event_link(event_id=session.event_id))

    )
    event_invitation = await events_crud.create_event_invitation(
        from_user_id=current_user.id,
        to_user_id=to_user_id,
        session_id=session_id
    )

    invitation = await events_crud.get_event_invitation(event_invitation_id=event_invitation.id)
    return await build_event_invitation_object(
        event_invitation=invitation,
        session=db,
        current_user=current_user
    )


@api_router.post('/{session_id}/registrations', response_model=EventSessionRegistration)
async def register_to_event_session(
    session_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.start_date < datetime.now():
        raise HTTPException(
            status_code=400, detail="Нельзя зарегистрироваться на прошедшую сессию")
    db_registration_status = await events_crud.get_event_session_registration_status(
        session_id=session_id,
        user_id=current_user.id
    )
    if db_registration_status:
        raise HTTPException(
            status_code=400, detail="Вы уже зарегистрированы на эту сессию")
    if event_session.registration_closed:
        raise HTTPException(
            status_code=400, detail="Регистрация на сессию закрыта")
    event = await events_crud.get_event_by_id(
        event_id=event_session.event_id
    )
    await NotificationsCRUD(db).create_notification(
        user_id=event.counterparty.user_id,
        text=f"Пользователь {current_user.name} зарегистрировался на "+get_html_link(
            text=f"мероприятие {event.name}", href=get_session_link(event_session.id))
    )
    db_registration = await events_crud.register_to_event_session(
        session_id=session_id,
        user_id=current_user.id
    )
    return await events_crud.get_event_registration_by_id(
        event_registration_id=db_registration.id
    )


@api_router.delete('/{session_id}/registrations', status_code=204)
async def unregister_from_event_session(
    session_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.start_date < datetime.now():
        raise HTTPException(
            status_code=400, detail="Нельзя отменить регистрацию на прошедшую сессию")
    db_registration = await events_crud.get_event_session_registration(
        session_id=session_id,
        user_id=current_user.id
    )
    if not db_registration:
        raise HTTPException(
            status_code=400, detail="Вы не зарегистрированы на эту сессию")
    await events_crud.delete(db_registration)


@api_router.get('/{session_id}/registrations', response_model=List[EventSessionRegistration])
async def get_event_session_registrations(
    session_id: uuid.UUID,
    query_string: str = Query(None),
    page: int = Query(1, ge=1),

    status: Literal["all", *
                    [e.value for e in EventRegistrationStatus]] = Query("all"),  # type: ignore

    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer)
):
    events_crud = EventsCRUD(db)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой сессии")
    registrations = await events_crud.get_event_session_registrations(
        session_id=session_id,
        status=status,
        query_string=query_string,
        page=page
    )
    return registrations


@api_router.get('/{session_id}/registrations/me', response_model=EventSessionRegistrationFull | None)
async def get_my_event_session_registration(
    session_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    events_crud = EventsCRUD(db)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    db_registration = await events_crud.get_event_session_registration(
        session_id=session_id,
        user_id=current_user.id
    )
    if not db_registration:
        return None
    return db_registration


@api_router.post('/{session_id}/registrations/reject-pending', status_code=204)
async def reject_pending_event_session_registration(
    session_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer)
):
    events_crud = EventsCRUD(db)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой сессии")
    await events_crud.reject_pending_event_session_registrations(
        session_id=session_id
    )
