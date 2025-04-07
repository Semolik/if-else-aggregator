from OSMPythonTools.nominatim import Nominatim
from schemas.events import Coordinates


def city_name_to_coordinates(
    city_name: str,
) -> tuple[Coordinates, str] | None:
    nominatim = Nominatim()
    result = nominatim.query(city_name)

    if not result or len(result.toJSON()) == 0:
        return None

    location = result.toJSON()[0]

    return Coordinates(
        latitude=location["lat"],
        longitude=location["lon"]
    ), location['name']


def coordinates_to_city_name(
    latitude: float,
    longitude: float,
) -> str | None:
    nominatim = Nominatim()
    result = nominatim.query(latitude, longitude, reverse=True)

    if not result or len(result.toJSON()) == 0:
        return None

    location = result.toJSON()[0]
    if 'address' in location:
        location = location['address']
        if 'city' in location:
            return location['city']
