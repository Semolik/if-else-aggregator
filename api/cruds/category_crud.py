
from typing import Literal
import uuid
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from cruds.base_crud import BaseCRUD
from models.categories_models import Category


class CategoriesCRUD(BaseCRUD):

    async def create_category(
            self,
            name: str,
            description: str = None,
            parent_id: uuid.UUID = None
    ) -> Category:
        """Создать новую категорию"""
        category = await self.create(Category(
            name=name,
            description=description,
            parent_id=parent_id
        ))
        return category

    async def get_category_by_id(self, id: uuid.UUID, with_parent: bool = False):
        query = select(Category).where(Category.id == id)

        if with_parent:
            query = query.where(
                Category.parent_id.isnot(None)
            )
        result = await self.db.execute(query.options(
            selectinload(Category.subcategories).selectinload(
                Category.subcategories),

        ))
        return result.scalars().first()

    async def get_categories(self, parent_id: uuid.UUID = None, string_query: str = None):
        query = select(Category)

        if parent_id is None:
            query = query.where(Category.parent_id.is_(None))
        else:
            query = query.where(Category.parent_id == parent_id)

        if string_query:
            query = query.where(
                func.lower(Category.name).contains(func.lower(string_query))
            )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_available_categories(self, string_query: str = None):
        """Получить доступные категории для создания мероприятия"""
        query = select(Category).where(Category.parent_id.is_not(None))

        if string_query:
            query = query.where(
                func.lower(Category.name).contains(func.lower(string_query))
            )

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_subcategories(self, parent_id: uuid.UUID):
        """Получить подкатегории для указанной родительской категории"""
        query = select(Category).where(Category.parent_id == parent_id)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_category(
            self,
            category: Category,
            name: str = None,
            description: str = None,
            parent_id: uuid.UUID = None
    ) -> Category:

        category.name = name
        category.description = description
        category.parent_id = parent_id
        return await self.update(category)
