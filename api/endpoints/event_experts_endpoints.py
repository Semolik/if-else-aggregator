from typing import List, Literal
from utilities.files import save_image
from cruds.events_cruds import EventsCRUD
from schemas.events import EventExpertRead, EventExpertUpdate
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from core.users_controller import current_user, current_organizer, optional_current_user
from db.session import get_async_session


api_router = APIRouter(prefix="/{event_id}/experts")


@api_router.get('', response_model=List[EventExpertRead])
async def get_event_experts(
    event_id: uuid.UUID,
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    experts = await events_crud.get_event_experts(
        event_id=event_id,
    )
    return experts


@api_router.post('', status_code=201, response_model=EventExpertRead)
async def create_event_expert(
    event_id: uuid.UUID,
    name: str = Form(...),
    position: str = Form(...),
    order: int = Form(...),
    image: UploadFile = File(None),
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    events_crud = EventsCRUD(db)
    db_event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not db_event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    if db_event.counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    db_image = None
    if image:
        db_image = await save_image(
            db=db,
            upload_file=image,
        )
    db_expert = await events_crud.create_event_expert(
        event_id=event_id,
        name=name,
        position=position,
        order=order,
        image_id=db_image.id if db_image else None
    )
    return await events_crud.get_event_expert_by_id(
        event_expert_id=db_expert.id,
    )
