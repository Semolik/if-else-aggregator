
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

    async def get_categories(self, parent_id: uuid.UUID = None):
        query = select(Category)

        if parent_id is None:
            query = query.where(Category.parent_id.is_(None))
        else:
            query = query.where(Category.parent_id == parent_id)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def search_categories(self, name: str, limit: int = 10):

        query = select(Category).where(
            Category.name.ilike(f'%{name}%'),
            Category.parent_id.isnot(None)
        ).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_subcategories(self, parent_id: uuid.UUID):
        """Получить подкатегории для указанной родительской категории"""
        query = select(Category).where(Category.parent_id == parent_id)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_category(
            self,
            category_id: uuid.UUID,
            name: str = None,
            description: str = None,
            parent_id: uuid.UUID = None
    ) -> Category:
        """Обновить категорию"""
        category = await self.get_category_by_id(category_id)
        if not category:
            return None

        if name is not None:
            category.name = name
        if description is not None:
            category.description = description
        if parent_id is not None and parent_id != category.id:
            category.parent_id = parent_id

        await self.db.commit()
        return category

    async def delete_category(self, category_id: uuid.UUID) -> bool:
        """Удалить категорию"""
        category = await self.get_category_by_id(category_id)
        if not category:
            return False

        await self.db.delete(category)
        await self.db.commit()
        return True
