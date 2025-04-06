from OSMPythonTools.nominatim import Nominatim
from schemas.events import Coordinates


def city_name_to_coordinates(
    city_name: str,
):
    nominatim = Nominatim()
    result = nominatim.query(city_name)

    if not result or len(result.toJSON()) == 0:
        return None

    location = result.toJSON()[0]

    return Coordinates(
        latitude=location["lat"],
        longitude=location["lon"]
    ), location['name']
