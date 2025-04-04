from typing import List
from pydantic import BaseModel
from cruds.users_crud import UsersCRUD
from utilities.files import validate_content_length, save_file
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, Form
from schemas.counterparties import CounterpartyCreate, Passport, CounterpartyRequestRead, Counterparty
from core.users_controller import current_admin, current_moderator, current_user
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
