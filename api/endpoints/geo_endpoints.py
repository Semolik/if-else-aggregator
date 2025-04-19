
from typing import List, Optional
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
import requests
from utilities.events import set_event_interested_status
from schemas.geo import Coordinates, GeoDecoderResult
from schemas.events import CityRead, EventRead
from cruds.cities_crud import CitiesCRUD
from utilities.cities import city_name_to_coordinates
from core.users_controller import current_organizer, optional_current_user
from models.user_models import User
from db.session import get_async_session
from core.config import settings

api_router = APIRouter(prefix="/geo", tags=["geo"])


@api_router.get("/cities/city-to-coordinates", response_model=CityRead, dependencies=[Depends(current_organizer)])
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


@api_router.get("/cities", response_model=List[CityRead])
async def get_cities(
    db=Depends(get_async_session),
):
    """
    Получить список городов
    """
    cities_crud = CitiesCRUD(db)
    return await cities_crud.get_used_cities()


@api_router.get("/cities/{city_id}/events", response_model=List[EventRead])
async def get_events_by_city(
    city_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    """
    Получить события по id города
    """
    cities_crud = CitiesCRUD(db)
    db_city = await cities_crud.get_city_by_id(city_id)
    if db_city is None:
        raise HTTPException(status_code=404, detail="Город не найден")
    events = await cities_crud.get_events_by_city(city_id)
    return [
        await set_event_interested_status(
            db_event=event,
            session=db,
            current_user=current_user
        ) for event in events
    ]


@api_router.get("/cities/all", response_model=List[CityRead])
async def get_all_cities(
    query_string: Optional[str] = Query(None),
    db=Depends(get_async_session),
):
    """
    Получить список городов
    """
    cities_crud = CitiesCRUD(db)
    return await cities_crud.get_cities(query_string=query_string)


@api_router.get("/geocode", response_model=List[GeoDecoderResult], dependencies=[Depends(current_organizer)])
def geocoder_request(
    name: str,
):
    response = requests.get(
        f"https://geocode-maps.yandex.ru/v1/?apikey={settings.MAPS_API_KEY}&geocode={name}&format=json")
    if response.status_code != 200:
        raise HTTPException(
            status_code=500, detail="Ошибка получения данных с API Яндекс.Карт")
    data = response.json()
    return [
        GeoDecoderResult(
            name=feature['GeoObject']['metaDataProperty']['GeocoderMetaData']['text'],
            coordinates=Coordinates(
                latitude=feature['GeoObject']['Point']['pos'].split()[1],
                longitude=feature['GeoObject']['Point']['pos'].split()[0]
            ))
        for feature in data['response']['GeoObjectCollection']['featureMember']
    ]


@api_router.get("/geocode/coordinates-to-address", response_model=GeoDecoderResult, dependencies=[Depends(current_organizer)])
def coordinates_to_address(
    latitude: float,
    longitude: float,
):
    response = requests.get(
        f"https://geocode-maps.yandex.ru/v1/?apikey={settings.MAPS_API_KEY}&geocode={longitude},{latitude}&format=json")
    if response.status_code != 200:
        raise HTTPException(
            status_code=500, detail="Ошибка получения данных с API Яндекс.Карт")
    data = response.json()
    return GeoDecoderResult(
        name=data['response']['GeoObjectCollection']['featureMember'][0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['text'],
        coordinates=Coordinates(latitude=latitude, longitude=longitude)
    )
