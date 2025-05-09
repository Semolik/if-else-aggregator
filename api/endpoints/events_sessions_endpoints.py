from utilities.events import set_event_info
from cruds.events_cruds import EventsCRUD
from schemas.events import EventSessionRead, EventSessionCreate, EventSessionUpdate
from models.user_models import User
import uuid
from fastapi import APIRouter, Depends, HTTPException
from core.users_controller import current_user, optional_current_user
from db.session import get_async_session
api_router = APIRouter(
    prefix="/events/sessions", tags=["events_sessions"])


@api_router.get('/{session_id}', response_model=EventSessionRead)
async def get_event_session(
    session_id: uuid.UUID,
    session=Depends(get_async_session),
    current_user: User = Depends(optional_current_user)
):
    events_crud = EventsCRUD(session)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    event_session_object = EventSessionRead.model_validate(event_session)
    return event_session_object


@api_router.put('/{session_id}', response_model=EventSessionRead)
async def update_event_session(
    session_id: uuid.UUID,
    session_data: EventSessionUpdate,
    session=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    events_crud = EventsCRUD(session)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.event.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой сессии")
    updated_session = await events_crud.update_event_session(
        event_session=event_session,
        start_date=session_data.start_date,
        end_date=session_data.end_date,
        registration_closed=session_data.registration_closed
    )
    return updated_session


@api_router.delete('/{session_id}', status_code=204)
async def delete_event_session(
    session_id: uuid.UUID,
    session=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    events_crud = EventsCRUD(session)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if event_session.event.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой сессии")
    sessions_count = await events_crud.get_event_sessions_count(
        event_id=event_session.event_id
    )
    if sessions_count == 1:
        raise HTTPException(
            status_code=400, detail="Нельзя удалить единственную сессию мероприятия")
    await events_crud.delete(event_session)
