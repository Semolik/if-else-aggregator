from typing import List, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from schemas.events import CityRead
from cruds.cities_crud import CitiesCRUD
from utilities.cities import city_name_to_coordinates
from models.user_models import User, UserRole
from core.users_controller import current_user, current_moderator, current_admin, current_organizer
from db.session import get_async_session

api_router = APIRouter(prefix="/cities", tags=["cities"])


@api_router.get("/city-to-coordinates", response_model=CityRead, dependencies=[Depends(current_organizer)])
async def get_city(
    name: str,
    db=Depends(get_async_session),
):
    cities_crud = CitiesCRUD(db)
    db_city = await cities_crud.get_city_by_name(name=name)
    if db_city is None:
        city_info = city_name_to_coordinates(city_name=name)
        if city_info is None:
            raise HTTPException(status_code=404, detail="Город не найден")
        coordinates, name = city_info
        db_city = await cities_crud.get_city_by_coordinates(
            latitude=coordinates.latitude, longitude=coordinates.longitude
        )
        if db_city is None:
            db_city = await cities_crud.create_city(
                name=name,
                latitude=coordinates.latitude,
                longitude=coordinates.longitude,
            )
        return await cities_crud.get_city_by_id(db_city.id)
    else:
        return db_city


@api_router.get("", response_model=List[CityRead])
async def get_cities(
    db=Depends(get_async_session),
):
    """
    Получить список городов
    """
    cities_crud = CitiesCRUD(db)
    return await cities_crud.get_used_cities()
