from typing import Literal
import uuid
from pydantic import BaseModel
from schemas.events import EventReadShort
from schemas.tags import TagRead
from schemas.counterparties import CounterpartyInfo


class SearchEntity(BaseModel):
    id: uuid.UUID
    entity_type: Literal["event", "tag", "counterparty"]
    entity_data: EventReadShort | TagRead | CounterpartyInfo
