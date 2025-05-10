from typing import List, Literal
from cruds.notifications_crud import NotificationsCRUD
from cruds.category_crud import CategoriesCRUD
from cruds.users_crud import UsersCRUD
from utilities.files import validate_content_length, save_file
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, Form
from schemas.counterparties import CounterpartyCreate, CounterpartyRequestRead, CounterpartyUpdate
from core.users_controller import current_admin, current_moderator, current_user
from db.session import get_async_session
from cruds.counterparties_crud import CounterpartiesCRUD


api_router = APIRouter(
    prefix="/counterparties/requests", tags=["counterparties_requests"])


@api_router.get("", response_model=List[CounterpartyRequestRead])
async def get_all_counterparties_requests(
    db=Depends(get_async_session),
    page: int = Query(1, ge=1),
    status: Literal['accepted', 'rejected', 'pending', 'all'] = Query(...),
    query: str = Query(...),
    current_user: User = Depends(current_moderator),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_counterparties_requests(page=page, status=status, query_string=query)


@api_router.post("", dependencies=[Depends(validate_content_length(mb_size=20))], response_model=CounterpartyRequestRead)
async def create_accreditation_request(
    files: List[UploadFile],
    counterparty_id: uuid.UUID = Query(None),
    counterparty=Form(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    try:
        counterparty = CounterpartyCreate.model_validate_json(counterparty)
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=str(e),
        )

    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty = None
    if counterparty_id:
        db_counterparty = await counterparties_crud.get_counterparty_by_id(counterparty_id)
        if not db_counterparty:
            raise HTTPException(status_code=404, detail="Контрагент не найден")
        if db_counterparty.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Нет доступа")
    else:
        db_counterparty = await counterparties_crud.create_counterparty(
            user_id=current_user.id
        )
        await counterparties_crud.create_counterparty_contacts(
            counterparty_id=db_counterparty.id,
        )

    files = [await save_file(db=db, upload_file=file) for file in files]
    if not files:
        raise HTTPException(
            status_code=400, detail="Необходимо загрузить подтверждающие документы")
    sphere = await CategoriesCRUD(db).get_category_by_id(counterparty.sphere_id)
    if not sphere:
        raise HTTPException(
            status_code=404, detail="Сфера деятельности не найдена")
    db_passport_id = None
    db_legal_entity_id = None
    if counterparty.passport:
        db_passport = await counterparties_crud.create_passport(
            first_name=counterparty.passport.first_name,
            last_name=counterparty.passport.last_name,
            patronymic=counterparty.passport.patronymic,
            birth_date=counterparty.passport.birth_date,
            passport_series=counterparty.passport.passport_series,
            passport_number=counterparty.passport.passport_number,
            passport_date=counterparty.passport.passport_date,
            passport_code=counterparty.passport.passport_code,
            passport_address=counterparty.passport.passport_address,
            passport_issued_by=counterparty.passport.passport_issued_by
        )
        db_passport_id = db_passport.id
    if counterparty.legal_entity_or_organization:
        db_legal_entity = await counterparties_crud.create_legal_entity_or_organization(
            kpp=counterparty.legal_entity_or_organization.kpp
        )
        db_legal_entity_id = db_legal_entity.id
    db_counterparty_request = await counterparties_crud.create_counterparty_request(
        counterparty_id=db_counterparty.id,
        sphere_id=sphere.id,
        passport_id=db_passport_id,
        legal_entity_or_organization_id=db_legal_entity_id,
        name=counterparty.name,
        counterparty_type=counterparty.counterparty_type,
        legal_address=counterparty.legal_address,
        actual_address=counterparty.actual_address,
        ogrn=counterparty.ogrn,
        inn=counterparty.inn,
        files=files,
    )

    return await counterparties_crud.get_counterparty_request_by_id(
        db_counterparty_request.id
    )


@api_router.put('/{id}', response_model=CounterpartyRequestRead)
async def update_counterparty_request_status(
    id: uuid.UUID,
    request_data: CounterpartyUpdate,
    db=Depends(get_async_session),
    current_user: User = Depends(current_moderator),

):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty_request = await counterparties_crud.get_counterparty_request_by_id(id)
    if not db_counterparty_request:
        raise HTTPException(status_code=404, detail="Контрагент не найден")

    await counterparties_crud.update_counterparty_request(
        counterparty_request=db_counterparty_request,
        edit_by_user_id=current_user.id,
        name=request_data.name,
        ogrn=request_data.ogrn,
        inn=request_data.inn,
        legal_address=request_data.legal_address,
        actual_address=request_data.actual_address
    )
    if request_data.passport:
        db_passport = await counterparties_crud.get_passport_by_id(passport_id=db_counterparty_request.passport_id)
        await counterparties_crud.update_passport(
            passport=db_passport,
            first_name=request_data.passport.first_name,
            last_name=request_data.passport.last_name,
            patronymic=request_data.passport.patronymic,
            birth_date=request_data.passport.birth_date,
            passport_series=request_data.passport.passport_series,
            passport_number=request_data.passport.passport_number,
            passport_date=request_data.passport.passport_date,
            passport_code=request_data.passport.passport_code,
            passport_address=request_data.passport.passport_address,
            passport_issued_by=request_data.passport.passport_issued_by
        )
    if request_data.legal_entity_or_organization:
        db_legal_entity_or_organization = await counterparties_crud.get_legal_entity_or_organization_by_id(
            id=db_counterparty_request.legal_entity_or_organization_id
        )
        await counterparties_crud.update_legal_entity_or_organization(
            legal_entity_or_organization=db_legal_entity_or_organization,
            kpp=request_data.legal_entity_or_organization.kpp
        )
    return await counterparties_crud.get_counterparty_request_by_id(id)


@api_router.get('/has_accepted_counterparties', response_model=bool)
async def has_accepted_counterparties(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    has_accepted_counterparties = bool(
        await counterparties_crud.get_last_accepted_request(user_id=current_user.id)
    )
    return has_accepted_counterparties


@api_router.put(
    '/{id}/status', dependencies=[Depends(current_moderator)],
    response_model=CounterpartyRequestRead)
async def update_counterparty_request_status(
    id: uuid.UUID,
    accepted: bool | None = Query(None),
    db=Depends(get_async_session),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty_request = await counterparties_crud.get_counterparty_request_by_id(id)
    if not db_counterparty_request:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    await counterparties_crud.update_counterparty_request_status(
        counterparty=db_counterparty_request,
        status=accepted
    )
    db_counterparty = await counterparties_crud.get_counterparty_by_id(
        db_counterparty_request.counterparty_id
    )
    await NotificationsCRUD(db).create_notification(
        user_id=db_counterparty.user_id,
        text=f"Статус вашей заявки на аккредитацию {db_counterparty_request.name}" +
        f" от {db_counterparty_request.created_at.strftime('%d.%m.%Y в %H:%M')}" +
        f" изменен на {'Принята' if accepted else 'Отклонена'}"
    )
    has_accepted_counterparties = bool(
        await counterparties_crud.get_last_accepted_request(user_id=db_counterparty.user_id)
    )
    if not has_accepted_counterparties and db_counterparty.user.role == UserRole.ORGANIZER:
        await UsersCRUD(db).update_user_role(
            user=db_counterparty.user,
            role=UserRole.USER
        )
    if has_accepted_counterparties and db_counterparty.user.role == UserRole.USER:
        await UsersCRUD(db).update_user_role(
            user=db_counterparty.user,
            role=UserRole.ORGANIZER
        )
    return await counterparties_crud.get_counterparty_request_by_id(id)


@api_router.get("/my", response_model=List[CounterpartyRequestRead])
async def get_counterparties_requests(
    db=Depends(get_async_session),
    page: int = Query(1, ge=1),
    current_user: User = Depends(current_user),
):
    counterparties_crud = CounterpartiesCRUD(db)
    return await counterparties_crud.get_counterparties_requests(page=page, user_id=current_user.id, status='all')


@api_router.get('/{id}', response_model=CounterpartyRequestRead)
async def get_counterparty_request(
        id: uuid.UUID,
        db=Depends(get_async_session),
):
    counterparties_crud = CounterpartiesCRUD(db)
    db_counterparty_request = await counterparties_crud.get_counterparty_request_by_id(id)
    if not db_counterparty_request:
        raise HTTPException(status_code=404, detail="Контрагент не найден")
    return db_counterparty_request
