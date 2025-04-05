from typing import List
from cruds.events_cruds import EventsCRUD
from schemas.events import AreaInfo, EventRead
from cruds.users_crud import UsersCRUD
from utilities.files import validate_content_length, save_file
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, Form
from core.users_controller import current_admin, current_moderator, current_user
from db.session import get_async_session
from cruds.counterparties_crud import CounterpartiesCRUD


api_router = APIRouter(
    prefix="/events", tags=["event"])


@api_router.get('', response_model=List[EventRead])
async def get_events_in_area(
    lower_left_latitude: float = Query(...),
    lower_left_longitude: float = Query(...),
    upper_right_latitude: float = Query(...),
    upper_right_longitude: float = Query(...),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    events = await events_crud.get_events_in_area(
        lower_left_latitude=lower_left_latitude,
        lower_left_longitude=lower_left_longitude,
        upper_right_latitude=upper_right_latitude,
        upper_right_longitude=upper_right_longitude,
    )
    return events
