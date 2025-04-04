from typing import List
from pydantic import BaseModel
from cruds.users_crud import UsersCRUD
from utilities.files import validate_content_length, save_file
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, Form
from schemas.counterparties import CounterpartyCreate, CounterpartyInfo, Passport, CounterpartyRequestRead, Counterparty
from core.users_controller import current_admin, current_moderator, current_user, current_organizer
from db.session import get_async_session
from cruds.counterparties_crud import CounterpartiesCRUD

api_router = APIRouter(prefix="/counterparties", tags=["counterparties"])


@api_router.get('/my', response_model=List[Counterparty])
async def get_my_counterparties(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_counterparties(user_id=current_user.id)


@api_router.get('/favorites', response_model=List[CounterpartyInfo])
async def get_favorite_counterparties(
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_favorite_counterparties(
        user_id=current_user.id, page=page)


@api_router.put("/{counterparty_id}/favorite-status", response_model=bool)
async def set_favorite_status(
    counterparty_id: uuid.UUID,
    status: bool = Query(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if not db_counterparty.last_accepted_request:
        raise HTTPException(status_code=403, detail="Контрагент не принят")
    favorite_relation = await counterparties_crud.get_counterparty_favorites_relation(
        user_id=current_user.id, counterparty_id=counterparty_id)
    if not status and favorite_relation:
        await counterparties_crud.delete(favorite_relation)
    elif status and not favorite_relation:
        await counterparties_crud.create_counterparty_favorites_relation(
            user_id=current_user.id, counterparty_id=counterparty_id)
    return status


@api_router.get("/{counterparty_id}/requests", response_model=List[CounterpartyRequestRead])
async def get_counterparties(
    db=Depends(get_async_session),
    page: int = Query(1, ge=1),
    current_user: User = Depends(current_moderator),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_counterparties_requests(page=page)


@api_router.get("/{id}", response_model=CounterpartyRequestRead)
async def get_counterparty(
    id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = await counterparties_crud.get_counterparty_by_id(id)
    if not db_counterparty:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    if db_counterparty.user_id != current_user.id and not current_user.role_equal_or_higher(
            UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    return db_counterparty
