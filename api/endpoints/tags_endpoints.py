import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query

from utilities.tags import set_tag_favorite_status
from utilities.events import set_event_info
from cruds.events_cruds import EventsCRUD
from schemas.events import EventRead
from cruds.tags_crud import TagsCRUD
from core.users_controller import current_user, current_moderator, current_organizer, optional_current_user
from db.session import get_async_session
from models.user_models import User
from core.config import settings

from schemas.tags import TagCreate, TagRead, TagUpdate


api_router = APIRouter(prefix="/tags", tags=["tags"])


@api_router.post("", response_model=TagRead)
async def create_tag(
    tag: TagCreate,
    db=Depends(get_async_session),
    current_user: User = Depends(current_organizer),
):
    tag_crud = TagsCRUD(db)
    db_tag = await tag_crud.get_tag_by_name(name=tag.name)
    if db_tag:
        raise HTTPException(
            status_code=400, detail="Тег с таким именем уже существует")
    all_tags_count = await TagsCRUD(db).all_tags_count()
    if all_tags_count >= settings.MAX_TAGS:
        raise HTTPException(
            status_code=400, detail="Достигнуто максимальное количество тегов")
    db_tag = await tag_crud.create_tag(name=tag.name)
    return await tag_crud.get_tag_by_id(db_tag.id)


@api_router.put("/{tag_id}/favorite-status", response_model=bool)
async def set_favorite_status(
    tag_id: uuid.UUID,
    status: bool = Query(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    tag_crud = TagsCRUD(db)
    db_tag = await tag_crud.get_tag_by_id(tag_id)
    if not db_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    favorite_relation = await tag_crud.get_favorite_tag_relation(
        user_id=current_user.id, tag_id=tag_id)
    if not status and favorite_relation:
        await tag_crud.delete(favorite_relation)
    elif status and not favorite_relation:
        await tag_crud.create_favorite_tag_relation(
            user_id=current_user.id, tag_id=tag_id)
    return status


@api_router.get("", response_model=List[TagRead])
async def get_tags(
    db=Depends(get_async_session),
    query: str = Query(None),
):
    tag_crud = TagsCRUD(db)
    tags = await tag_crud.get_tags(query_string=query)
    return tags


@api_router.get("/popular", response_model=List[TagRead])
async def get_popular_tags(
    db=Depends(get_async_session),
    query: str = Query(None),
):
    tag_crud = TagsCRUD(db)
    tags = await tag_crud.get_tags(query_string=query, limit=8)
    return [await set_tag_favorite_status(
        db_tag=tag,
        session=db,
        current_user=None,
        schema=TagRead
    ) for tag in tags]


@api_router.get("/favorites/popular", response_model=List[TagRead])
async def get_favorite_popular_tags(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    tag_crud = TagsCRUD(db)
    tags = await tag_crud.get_favorite_tags(
        user_id=current_user.id, limit=8)
    return [await set_tag_favorite_status(
        db_tag=tag,
        session=db,
        current_user=current_user,
        schema=TagRead
    ) for tag in tags]


@api_router.get("/favorites", response_model=List[TagRead])
async def get_favorite_tags(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    tag_crud = TagsCRUD(db)
    tags = await tag_crud.get_favorite_tags(user_id=current_user.id)
    return [await set_tag_favorite_status(
        db_tag=tag,
        session=db,
        current_user=current_user,
        schema=TagRead
    ) for tag in tags]


@api_router.put("/{tag_id}", response_model=TagRead, dependencies=[Depends(current_moderator)])
async def update_tag(
    tag_id: uuid.UUID,
    tag: TagUpdate,
    db=Depends(get_async_session)
):
    tag_crud = TagsCRUD(db)
    db_tag = await tag_crud.get_tag_by_id(tag_id)
    if not db_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    db_tag = await tag_crud.update_tag(tag=db_tag, name=tag.name)
    return db_tag


@api_router.delete("/{tag_id}", status_code=204, dependencies=[Depends(current_moderator)])
async def delete_tag(
    tag_id: uuid.UUID,
    db=Depends(get_async_session)
):
    tag_crud = TagsCRUD(db)
    db_tag = await tag_crud.get_tag_by_id(tag_id)
    if not db_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    await tag_crud.deactivate_tag(db_tag)


@api_router.get("/{tag_id}", response_model=TagRead)
async def get_tag_by_id(
    tag_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    tag_crud = TagsCRUD(db)
    db_tag = await tag_crud.get_tag_by_id(tag_id)
    if not db_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    return await set_tag_favorite_status(
        db_tag=db_tag,
        session=db,
        current_user=current_user,
        schema=TagRead
    )


@api_router.get("/{tag_id}/events", response_model=List[EventRead])
async def get_events_by_tag(
    tag_id: uuid.UUID,
    page: int = Query(1, ge=1),
    current_user: User = Depends(optional_current_user),
    db=Depends(get_async_session),
):
    events_crud = EventsCRUD(db)
    tag_crud = TagsCRUD(db)
    db_tag = await tag_crud.get_tag_by_id(tag_id)
    if not db_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    events = await events_crud.get_events_by_tag(
        tag_id=tag_id,
        page=page
    )
    return [await set_event_info(
        db_event=event,
        session=db,
        current_user=current_user,
        schema=EventRead
    ) for event in events]
