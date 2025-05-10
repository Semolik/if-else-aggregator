from sqlalchemy import case, desc, and_, or_
import uuid
from datetime import datetime, time
from typing import List, Literal, Optional
from pydantic import Tag
from sqlalchemy import delete, select, desc, func, update
from sqlalchemy.orm import selectinload
from cruds.base_crud import BaseCRUD
from models.notifications_models import Notification


class NotificationsCRUD(BaseCRUD):

    async def get_notifications(self, user_id: uuid.UUID) -> List[Notification]:
        query = (
            select(Notification)
            .options(selectinload(Notification.user))
            .where(Notification.user_id == user_id)
            .order_by(desc(Notification.created_at))
        )
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_unread_notifications_count(self, user_id: uuid.UUID) -> int:
        query = (
            select(func.count(Notification.id))
            .where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none() or 0

    async def read_all_notifications(self, user_id: uuid.UUID) -> None:
        query = (
            update(Notification)
            .where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
            .values(is_read=True)
        )
        await self.db.execute(query)
        await self.db.commit()

    async def create_notification(self, user_id: uuid.UUID, text: str) -> Notification:
        return await self.create(
            Notification(
                user_id=user_id,
                text=text,
            )
        )
