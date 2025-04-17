from datetime import datetime
from typing import List
from utilities.events import set_event_interested_status
from schemas.users import UserReadShort
from models.events_models import EventInviteStatus
from schemas.events_invitations import EventInvitationRead
from cruds.events_cruds import EventsCRUD
from cruds.users_crud import UsersCRUD
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query,  Form
from core.users_controller import current_user
from db.session import get_async_session
from models.user_models import User
api_router = APIRouter(
    prefix="/events/invitations", tags=["event_invitations"])


async def build_event_invitation_object(
    event_invitation,
    session,
    current_user
):
    event_invitation_object = EventInvitationRead.model_validate(
        event_invitation)
    event_invitation_object.event = await set_event_interested_status(
        db_event=event_invitation.event,
        session=session,
        current_user=current_user
    )
    return event_invitation_object


async def build_event_invitation_objects(event_invitations, session, current_user):
    event_invitations_objects = []
    for event_invitation in event_invitations:

        event_invitations_objects.append(await build_event_invitation_object(
            event_invitation=event_invitation,
            session=session,
            current_user=current_user
        ))
    return event_invitations_objects


@api_router.post("", response_model=EventInvitationRead)
async def create_event_invitation(
    event_id: uuid.UUID,
    to_user_id: uuid.UUID,
    current_user: User = Depends(current_user),
    session=Depends(get_async_session)
):
    users_crud = UsersCRUD(session)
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
    events_crud = EventsCRUD(session)
    event = await events_crud.get_event_by_id(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if event.start_date < datetime.now():
        raise HTTPException(
            status_code=400, detail="Нельзя пригласить на прошедшее мероприятие")
    event_invitation = await events_crud.get_event_invitation_by_from_and_to_user(
        from_user_id=current_user.id,
        to_user_id=to_user_id,
        event_id=event_id
    )
    if event_invitation:
        raise HTTPException(
            status_code=400, detail="Приглашение уже отправлено")
    event_invitation = await events_crud.create_event_invitation(
        from_user_id=current_user.id,
        to_user_id=to_user_id,
        event_id=event_id
    )

    invitation = await events_crud.get_event_invitation(event_invitation_id=event_invitation.id)
    return await build_event_invitation_object(
        event_invitation=invitation,
        session=session,
        current_user=current_user
    )


@api_router.delete("/{event_invitation_id}", status_code=204)
async def delete_event_invitation(
    event_invitation_id: uuid.UUID,
    current_user: User = Depends(current_user),
    session=Depends(get_async_session)
):
    events_crud = EventsCRUD(session)
    event_invitation = await events_crud.get_event_invitation(event_invitation_id=event_invitation_id)
    if not event_invitation:
        raise HTTPException(status_code=404, detail="Приглашение не найдено")
    if event_invitation.from_user.id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Нет прав на удаление приглашения")

    await events_crud.delete(event_invitation)


@api_router.get("", response_model=List[EventInvitationRead])
async def get_event_invitations(
    current_user: User = Depends(current_user),
        page: int = Query(1, ge=1),
    session=Depends(get_async_session)
):
    invitations = await EventsCRUD(session).get_event_invitations_by_user_id(
        user_id=current_user.id,
        page=page
    )
    return await build_event_invitation_objects(
        event_invitations=invitations,
        session=session,
        current_user=current_user
    )


@api_router.get("/sent", response_model=List[EventInvitationRead])
async def get_sent_event_invitations(
    current_user: User = Depends(current_user),
    page: int = Query(1, ge=1),
    session=Depends(get_async_session)
):
    events_crud = EventsCRUD(session)
    invitations = await events_crud.get_sent_event_invitations_by_user_id(
        user_id=current_user.id,
        page=page
    )
    return await build_event_invitation_objects(
        event_invitations=invitations,
        session=session,
        current_user=current_user
    )


@api_router.get("/{event_id}", response_model=List[EventInvitationRead])
async def get_event_invitations_users(
    event_id: uuid.UUID,
    current_user: User = Depends(current_user),
    session=Depends(get_async_session)
):
    events_crud = EventsCRUD(session)
    event = await events_crud.get_event_by_id(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")

    event_invitations = await events_crud.get_event_invitations_users_by_event_id(
        event_id=event_id,
        user_id=current_user.id
    )

    return await build_event_invitation_objects(event_invitations, session, current_user)


@api_router.put("/{event_invitation_id}/status", response_model=EventInvitationRead)
async def update_event_invitation_status(
    event_invitation_id: uuid.UUID,
    status: EventInviteStatus = Form(...),
    current_user: User = Depends(current_user),
    session=Depends(get_async_session)
):
    events_crud = EventsCRUD(session)
    event_invitation = await events_crud.get_event_invitation(event_invitation_id=event_invitation_id)
    if not event_invitation:
        raise HTTPException(status_code=404, detail="Приглашение не найдено")
    if event_invitation.to_user.id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Нет прав на изменение статуса приглашения")
    if event_invitation.status != status and status == EventInviteStatus.ACCEPTED:
        user_event_intetested = await events_crud.get_interested_event_relation(
            event_id=event_invitation.event.id,
            user_id=current_user.id
        )
        if not user_event_intetested:
            await events_crud.create_interested_event_relation(
                event_id=event_invitation.event.id,
                user_id=current_user.id
            )
    invitation = await events_crud.update_event_invitation_status(
        event_invitation=event_invitation,
        status=status
    )
    return await build_event_invitation_object(
        event_invitation=invitation,
        session=session,
        current_user=current_user
    )


@api_router.post("/{event_invitation_id}/viewed", response_model=EventInvitationRead)
async def set_event_invitation_viewed(
    event_invitation_id: uuid.UUID,
    current_user: User = Depends(current_user),
    session=Depends(get_async_session)
):
    events_crud = EventsCRUD(session)
    event_invitation = await events_crud.get_event_invitation(event_invitation_id=event_invitation_id)
    if not event_invitation:
        raise HTTPException(status_code=404, detail="Приглашение не найдено")
    if event_invitation.to_user.id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Нет прав на изменение статуса приглашения")

    invitation = await events_crud.update_event_invitation_viewed(
        event_invitation=event_invitation, viewed=True
    )
    return await build_event_invitation_object(
        event_invitation=invitation,
        session=session,
        current_user=current_user
    )


@api_router.post("/viewed", status_code=204)
async def set_all_event_invitations_viewed(
    current_user: User = Depends(current_user),
    session=Depends(get_async_session)
):
    events_crud = EventsCRUD(session)
    await events_crud.set_all_event_invitations_viewed(user_id=current_user.id)


@api_router.get("/unviewed", response_model=int)
async def get_unviewed_event_invitations_count(
    current_user: User = Depends(current_user),
    session=Depends(get_async_session)
):
    events_crud = EventsCRUD(session)
    return await events_crud.get_unviewed_event_invitations_count(user_id=current_user.id)
