from typing import Optional
import uuid
from pydantic import BaseModel, Field


class TagBase(BaseModel):
    name: str = Field(..., description="Название тега",
                      min_length=1, max_length=50)


class TagCreate(TagBase):
    pass


class TagUpdate(BaseModel):
    name: str = Field(..., description="Новое название тега",
                      min_length=1, max_length=50)


class TagRead(TagBase):
    id: uuid.UUID
    events_count: int
    likes_count: int
    is_favorite: Optional[bool] = None

    class Config:
        from_attributes = True
