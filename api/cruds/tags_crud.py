import uuid
from sqlalchemy import func, select
from cruds.base_crud import BaseCRUD
from models.tags_models import Tag, FavoriteTagRelation
from models.events_models import EventTagRelation
from core.users_controller import get_user_manager_context


class TagsCRUD(BaseCRUD):
    async def create_tag(self, name: str) -> Tag:
        tag = await self.create(Tag(name=name))
        return tag

    async def get_tag_by_id(self, tag_id: uuid.UUID) -> Tag:
        query = await self.db.execute(select(Tag).where(Tag.id == tag_id, Tag.is_active == True))
        return query.scalars().first()

    async def get_tags(self, query_string: str = None, limit: int | None = None) -> list[Tag]:
        event_count_subquery = (
            select(EventTagRelation.tag_id, func.count(
                EventTagRelation.event_id).label("event_count"))
            .group_by(EventTagRelation.tag_id)
            .subquery()
        )

        query = (
            select(Tag)
            .outerjoin(event_count_subquery, Tag.id == event_count_subquery.c.tag_id)
            .order_by(func.coalesce(event_count_subquery.c.event_count, 0).desc())
        )

        if query_string:
            query = query.where(func.lower(Tag.name).like(
                f'%{query_string.lower()}%'))
        if limit:
            query = query.limit(limit)
        query = query.where(Tag.is_active == True)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_favorite_tags(self, user_id: uuid.UUID, limit: int | None = None) -> list[Tag]:
        query = select(Tag).join(
            FavoriteTagRelation,
            FavoriteTagRelation.tag_id == Tag.id
        ).where(
            FavoriteTagRelation.user_id == user_id,
            Tag.is_active == True
        ).order_by(FavoriteTagRelation.created_at.desc())
        if limit:
            query = query.limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_tag(self, tag: Tag, name: str) -> Tag:
        tag.name = name
        tag = await self.update(tag)
        return tag

    async def all_tags_count(self) -> int:
        query = select(func.count(Tag.id))
        result = await self.db.execute(query)
        return result.scalar()

    async def deactivate_tag(self, tag: Tag) -> Tag:
        tag.is_active = False
        tag = await self.update(tag)
        return tag

    async def get_tag_by_name(self, name: str) -> Tag:
        result = await self.db.execute(select(Tag).where(func.lower(Tag.name) == func.lower(name), Tag.is_active == True))
        return result.scalars().first()

    async def create_favorite_tag_relation(
            self,
            user_id: uuid.UUID,
            tag_id: uuid.UUID,
    ) -> FavoriteTagRelation:
        return await self.create(FavoriteTagRelation(
            user_id=user_id,
            tag_id=tag_id
        ))

    async def get_favorite_tag_relation(
            self,
            user_id: uuid.UUID,
            tag_id: uuid.UUID,
    ) -> FavoriteTagRelation:
        query = select(FavoriteTagRelation).where(
            FavoriteTagRelation.user_id == user_id,
            FavoriteTagRelation.tag_id == tag_id
        ).join(
            Tag,
            Tag.id == FavoriteTagRelation.tag_id
        ).where(
            Tag.is_active == True
        )
        result = await self.db.execute(query)
        return result.scalars().first()
