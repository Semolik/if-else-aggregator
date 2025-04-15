from pydantic import BaseModel


class Coordinates(BaseModel):
    latitude: float
    longitude: float


class GeoDecoderResult(BaseModel):
    name: str
    coordinates: Coordinates
