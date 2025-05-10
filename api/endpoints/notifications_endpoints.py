
from typing import List, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from cruds.notifications_crud import NotificationsCRUD
from schemas.notifications import NotificationRead
from utilities.events import set_event_info
from cruds.cities_crud import CitiesCRUD
from utilities.cities import city_name_to_coordinates
from core.users_controller import current_organizer, current_user
from models.user_models import User
from db.session import get_async_session
from core.config import settings

api_router = APIRouter(prefix="/notifications", tags=["notifications"])


@api_router.get("/", response_model=List[NotificationRead])
async def get_notifications(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    notifications_crud = NotificationsCRUD(db)
    return await notifications_crud.get_notifications(user_id=current_user.id)
