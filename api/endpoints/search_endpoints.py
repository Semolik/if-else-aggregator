from datetime import date
import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from cruds.search_crud import SearchCRUD
from schemas.search import SearchEntity
from cruds.tags_crud import TagsCRUD
from core.users_controller import current_user, current_moderator, current_organizer, optional_current_user
from db.session import get_async_session
from models.tags_models import Tag
from models.user_models import User


api_router = APIRouter(prefix="/search", tags=["search"])


@api_router.get("", response_model=List[SearchEntity])
async def search_entities(
    query: str = Query(...),
    online: bool | None = Query(None),
    tags_ids: list[uuid.UUID] | None = Query(None),
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    city_id: uuid.UUID | None = Query(None),
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    only_events = any(map(lambda el: el is not None, [
                      online, tags_ids, date_from, date_to, city_id]))
    return await SearchCRUD(db).search(
        query=query,

    )
