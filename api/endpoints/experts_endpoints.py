from typing import List, Literal
from utilities.files import save_image
from cruds.events_cruds import EventsCRUD
from schemas.events import EventExpertRead, EventExpertUpdate
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from core.users_controller import current_organizer
from db.session import get_async_session


api_router = APIRouter(prefix="/experts", tags=["experts"])


async def verify_event_expert_access(
    event_expert_id: uuid.UUID,
    current_user: User,
    events_crud: EventsCRUD
):
    db_expert = await events_crud.get_event_expert_by_id(
        event_expert_id=event_expert_id
    )
    if not db_expert:
        raise HTTPException(status_code=404, detail="Эксперт не найден")

    db_event = await events_crud.get_event_by_id(
        event_id=db_expert.event_id,
        load_relations=True
    )
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")

    return db_expert


@api_router.put('/{event_expert_id}', response_model=EventExpertRead)
async def update_event_expert(
    event_expert_id: uuid.UUID,
    expertData: EventExpertUpdate,
    current_user: User = Depends(current_organizer),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_expert = await verify_event_expert_access(event_expert_id, current_user, events_crud)

    await events_crud.update_event_expert(
        event_expert=db_expert,
        name=expertData.name,
        position=expertData.position,
        order=expertData.order,
    )
    return await events_crud.get_event_expert_by_id(
        event_expert_id=db_expert.id,
    )


@api_router.get('/{event_expert_id}', response_model=EventExpertRead)
async def get_event_expert(
    event_expert_id: uuid.UUID,
    current_user: User = Depends(current_organizer),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_expert = await verify_event_expert_access(event_expert_id, current_user, events_crud)

    return db_expert


@api_router.put('/{event_expert_id}/image', response_model=EventExpertRead)
async def update_event_expert_image(
    event_expert_id: uuid.UUID,
    image: UploadFile = File(...),
    current_user: User = Depends(current_organizer),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_expert = await verify_event_expert_access(event_expert_id, current_user, events_crud)

    db_image = await save_image(
        db=db,
        upload_file=image,
    )
    await events_crud.update_event_expert_image(
        event_expert=db_expert,
        image_id=db_image.id
    )
    return await events_crud.get_event_expert_by_id(
        event_expert_id=db_expert.id,
    )


@api_router.delete('/{event_expert_id}/image', status_code=204)
async def delete_event_expert_image(
    event_expert_id: uuid.UUID,
    current_user: User = Depends(current_organizer),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_expert = await verify_event_expert_access(event_expert_id, current_user, events_crud)

    return await events_crud.delete_event_expert_image(
        event_expert=db_expert,
    )


@api_router.delete('/{event_expert_id}', status_code=204)
async def delete_event_expert(
    event_expert_id: uuid.UUID,
    current_user: User = Depends(current_organizer),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_expert = await verify_event_expert_access(event_expert_id, current_user, events_crud)

    return await events_crud.delete(db_expert)
