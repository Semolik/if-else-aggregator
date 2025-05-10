from typing import List
from utilities.events import set_event_info
from models.events_models import EventInviteStatus
from schemas.events_invitations import EventInvitationRead
from cruds.events_cruds import EventsCRUD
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
    event_invitation_object.session.event = await set_event_info(
        db_event=event_invitation.session.event,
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
