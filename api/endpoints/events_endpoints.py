from datetime import datetime
from typing import List
from cruds.events_cruds import EventsCRUD
from schemas.events import AreaInfo, EventRead, InterestedStatus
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


@api_router.put('/{event_id}/interested-status', response_model=InterestedStatus)
async def set_interested_status(
    event_id: uuid.UUID,
    interested: bool = Query(..., description="Интерес к мероприятию"),
    visited: bool = Query(False, description="Отметка о посещении"),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    """
    Установить статус интереса к мероприятию и/или отметить как посещенное.

    - Если interested=True: добавить в список желаемых
    - Если interested=False: удалить из списка желаемых
    - Если visited=True: отметить как посещенное (только если дата мероприятия в прошлом)
    """
    events_crud = EventsCRUD(db)

    # Проверяем существование мероприятия
    event = await events_crud.get_event_by_id(event_id, load_relations=True)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")

    # Получаем текущее время для проверок
    now = datetime.now()

    # Проверка: если пользователь отмечает, что посетил мероприятие,
    # которое еще не состоялось
    if visited and event.start_date > now:
        raise HTTPException(
            status_code=400,
            detail="Нельзя отметить как посещенное мероприятие, которое еще не началось"
        )

    # Получаем существующую связь (если есть)
    relation = await events_crud.get_interested_event_relation(
        event_id=event_id,
        user_id=current_user.id
    )

    # Обработка логики добавления/удаления из списка желаемого
    if interested:
        if relation:
            # Если связь уже есть, обновляем статус посещения
            relation = await events_crud.update_interested_event_relation(
                event_user_interested=relation,
                visited=visited
            )
        else:
            # Создаем новую связь
            relation = await events_crud.create_interested_event_relation(
                event_id=event_id,
                user_id=current_user.id,
                visited=visited
            )

        return InterestedStatus(interested=True, visited=relation.visited)
    else:
        # Если пользователь больше не заинтересован, удаляем связь
        if relation:
            await events_crud.delete(relation)

        return InterestedStatus(interested=False, visited=False)
