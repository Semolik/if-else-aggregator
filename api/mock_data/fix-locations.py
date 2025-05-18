
import json
import os

from fastapi import HTTPException
import requests
from dotenv import load_dotenv
load_dotenv('../.env')


def geocoder_yandex_request(query_string: str, kind: str | None) -> None:

    params = {
        "apikey": os.getenv('MAPS_API_KEY'),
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


# print pwd
print(os.getcwd())


spheres = json.loads(open("api/mock_data/data-son.json").read())
for index, sphere in enumerate(spheres):

    for index_category, category in enumerate(sphere['categories']):

        for index_couterparty, counterparty in enumerate(category['counterparties']):

            for index_event, event in enumerate(counterparty['events']):
                print(
                    f"prepare {spheres[index]['categories'][index_category]['counterparties'][index_couterparty]['events'][index_event]['name']}")
                coordinates = spheres[index]['categories'][index_category]['counterparties'][
                    index_couterparty]['events'][index_event]['coordinates']
                if not coordinates:
                    spheres[index]['categories'][index_category]['counterparties'][index_couterparty]['events'][index_event]['location'] = None
                    continue
                request_data = geocoder_yandex_request(
                    query_string=coordinates.split(
                        ',')[1] + ',' + coordinates.split(',')[0],
                    kind=None
                )

                found_location = request_data['response']['GeoObjectCollection']['featureMember'][
                    0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['text']
                print(
                    "found location: ", found_location)

                spheres[index]['categories'][index_category]['counterparties'][
                    index_couterparty]['events'][index_event]['location'] = found_location

open("api/mock_data/data-son-new.json", "w").write(
    json.dumps(spheres, ensure_ascii=False, indent=4))
print("done")
