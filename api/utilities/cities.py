from OSMPythonTools.nominatim import Nominatim
import requests
from models.events_models import City
from cruds.cities_crud import CitiesCRUD
from schemas.events import Coordinates
from fastapi import HTTPException
from core.config import settings
from db.session import AsyncSession


def city_name_to_coordinates(
    city_name: str,
) -> tuple[Coordinates, str] | None:

    request_data = geocoder_yandex_request(
        query_string=city_name,
        kind="locality"
    )
    if not request_data['response']['GeoObjectCollection']['featureMember']:
        return None
    location = request_data['response']['GeoObjectCollection']['featureMember'][0]
    coordinates = location['GeoObject']['Point']['pos'].split()
    return Coordinates(
        latitude=float(coordinates[1]),
        longitude=float(coordinates[0])
    ), location['GeoObject']['metaDataProperty']['GeocoderMetaData']['text']


def geocoder_yandex_request(query_string: str, kind: str | None) -> None:

    params = {
        "apikey": settings.MAPS_API_KEY,
        "geocode": query_string,
        "format": "json",
        "results": 1,
    }
    if kind:
        params["kind"] = kind
    response = requests.get(
        f"https://geocode-maps.yandex.ru/v1/", params=params
    )

    if response.status_code != 200:
        raise HTTPException(
            status_code=500, detail="Ошибка получения данных с API Яндекс.Карт")
    data = response.json()
    return data


def coordinates_to_city_name(
    latitude: float,
    longitude: float,
) -> str | None:
    request_data = geocoder_yandex_request(
        query_string=f"{longitude},{latitude}",
        kind="locality"
    )

    return request_data['response']['GeoObjectCollection']['featureMember'][
        0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['text']


async def prepare_coordinates_to_get_city(latitude: float, longitude: float, db: AsyncSession) -> City:
    cities_crud = CitiesCRUD(db)
    request_data = geocoder_yandex_request(
        query_string=f"{longitude},{latitude}",
        kind="locality"
    )
    text_city = request_data['response']['GeoObjectCollection']['featureMember'][
        0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['text']
    for location in request_data['response']['GeoObjectCollection']['featureMember'][
            0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['Address']['Components']:
        city = await cities_crud.get_city_by_name(location['name'])
        if city:
            return city
    else:
        for location in request_data['response']['GeoObjectCollection']['featureMember'][
                0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['Address']['Components']:
            if location['name'] in text_city and location['kind'] == 'province':
                coordinates = city_name_to_coordinates(location['name'])
                return await cities_crud.create_city(
                    name=location['name'],
                    latitude=coordinates[0].latitude,
                    longitude=coordinates[0].longitude
                )
        else:
            coordinates = city_name_to_coordinates(location['name'])
            return await cities_crud.create_city(
                name=text_city,
                latitude=coordinates[0].latitude,
                longitude=coordinates[0].longitude
            )
