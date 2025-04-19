from datetime import date
import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query

from utilities.events import set_event_interested_status
from cruds.events_cruds import EventsCRUD
from cruds.search_crud import SearchCRUD
from schemas.search import SearchEntity
from cruds.tags_crud import TagsCRUD
from core.users_controller import optional_current_user
from db.session import get_async_session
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
    if not only_events:
        with db.no_autoflush:
            return await SearchCRUD(db).search(
                query=query,

            )
    if tags_ids:
        for tag_id in tags_ids:
            tag = await TagsCRUD(db).get_tag_by_id(tag_id)
            if not tag:
                raise HTTPException(status_code=404, detail="Tag not found")

    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=400, detail="Invalid date range")
    if date_from and date_to:
        if date_from > date.today() or date_to > date.today():
            raise HTTPException(status_code=400, detail="Invalid date range")

    with db.no_autoflush:
        events = await EventsCRUD(db).search_events(
            query_string=query,
            online=online,
            tags_ids=tags_ids,
            date_from=date_from,
            date_to=date_to,
            city_id=city_id,
        )
        events_with_interested = [
            await set_event_interested_status(
                db_event=events, session=db, current_user=current_user) for events in events]
        return [SearchEntity(id=event.id, entity_type='event',
                             entity_data=event) for event in events_with_interested]
