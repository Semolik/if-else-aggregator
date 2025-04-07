from typing import List, Literal, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from utilities.events import set_event_interested_status
from cruds.events_cruds import EventsCRUD
from schemas.events import EventRead
from models.user_models import User, UserRole
from core.users_controller import current_user, current_moderator, current_admin
from db.session import get_async_session
from cruds.category_crud import CategoriesCRUD
from schemas.categories import CategoryCreate, CategoryNested, CategoryRead, CategoryUpdate

api_router = APIRouter(prefix="/categories", tags=["categories"])


@api_router.post("", response_model=CategoryRead, dependencies=[Depends(current_moderator)])
async def create_category(
    category: CategoryCreate,
    db=Depends(get_async_session),
):
    category_crud = CategoriesCRUD(db)

    if category.parent_id:
        parent = await category_crud.get_category_by_id(category.parent_id)
        if not parent:
            raise HTTPException(
                status_code=404, detail="Родительская категория не найдена")
        if parent.parent_id is not None:
            raise HTTPException(
                status_code=400,
                detail="Максимальная вложенность категорий - 1 уровень")

    db_category = await category_crud.create_category(
        name=category.name,
        description=category.description,
        parent_id=category.parent_id
    )
    return await category_crud.get_category_by_id(db_category.id)


@api_router.get("", response_model=List[CategoryRead])
async def get_categories(
    parent_id: Optional[uuid.UUID] = Query(None),
    db=Depends(get_async_session),
):
    """
    Получить список категорий
    Если parent_id не указан - возвращаются корневые категории
    """
    category_crud = CategoriesCRUD(db)
    return await category_crud.get_categories(parent_id=parent_id)


@api_router.get("/search", response_model=List[CategoryRead])
async def search_categories(
    name: str,
    db=Depends(get_async_session),
):
    """Поиск категорий по имени с уровнем вложенности 1"""
    category_crud = CategoriesCRUD(db)
    categories = await category_crud.search_categories(name=name)
    return categories


@api_router.get("/{category_id}", response_model=CategoryNested)
async def get_category(
    category_id: uuid.UUID,
    db=Depends(get_async_session),
):
    """Получить категорию по ID с ее подкатегориями"""
    category_crud = CategoriesCRUD(db)
    category = await category_crud.get_category_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    return category


@api_router.get("/{category_id}/events", response_model=List[EventRead])
async def get_category_events(
    category_id: uuid.UUID,
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
    sort: Literal["date", "popularity"] = Query("date"),
):
    """Получить мероприятия в категории"""
    category_crud = CategoriesCRUD(db)
    db_category = await category_crud.get_category_by_id(category_id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    events_crud = EventsCRUD(db)
    with db.no_autoflush:
        events = await events_crud.get_category_events(
            category_id=category_id, page=page, sort=sort)
        events_objects = []

        for event in events:
            events_objects.append(await set_event_interested_status(
                db_event=event,
                session=db,
                current_user=current_user,
                schema=EventRead
            ))
        return events_objects


@api_router.put("/{category_id}", response_model=CategoryRead, dependencies=[Depends(current_moderator)])
async def update_category(
    category_id: uuid.UUID,
    category: CategoryUpdate,
    db=Depends(get_async_session),
):
    """Обновить категорию (только для модераторов)"""
    category_crud = CategoriesCRUD(db)

    # Проверка на существование категории
    existing_category = await category_crud.get_category_by_id(category_id)
    if not existing_category:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    # Если указан новый родитель, проверяем его существование
    if category.parent_id:
        parent = await category_crud.get_category_by_id(category.parent_id)
        if not parent:
            raise HTTPException(
                status_code=404, detail="Родительская категория не найдена")

        # Проверка, что категория не становится своим собственным родителем
        if category.parent_id == category_id:
            raise HTTPException(
                status_code=400,
                detail="Категория не может быть своим собственным родителем"
            )

    updated_category = await category_crud.update_category(
        category_id=category_id,
        name=category.name,
        description=category.description,
        parent_id=category.parent_id
    )

    return updated_category


@api_router.delete("/{category_id}", dependencies=[Depends(current_moderator)])
async def delete_category(
    category_id: uuid.UUID,
    db=Depends(get_async_session),
):
    """Удалить категорию (только для модераторов)"""
    category_crud = CategoriesCRUD(db)

    # Проверка существования категории
    existing_category = await category_crud.get_category_by_id(category_id)
    if not existing_category:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    success = await category_crud.delete_category(category_id)
    if not success:
        raise HTTPException(
            status_code=500, detail="Не удалось удалить категорию")

    return {"message": "Категория успешно удалена"}
