from typing import List, Optional
import uuid
from pydantic import BaseModel


class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None


class CategoryCreate(CategoryBase):
    parent_id: Optional[uuid.UUID] = None


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[uuid.UUID] = None


class CategoryRead(CategoryBase):
    id: uuid.UUID
    parent_id: Optional[uuid.UUID] = None
    subcategories_count: int = 0

    class Config:
        from_attributes = True


# Для рекурсивного представления категорий с подкатегориями
class CategoryNested(CategoryRead):

    subcategories: List["CategoryNested"] = []

    class Config:
        from_attributes = True


CategoryNested.model_rebuild()
