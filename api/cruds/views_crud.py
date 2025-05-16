from datetime import datetime
import uuid
from fastapi import Request
from sqlalchemy import func, or_, select
from models.views_models import View
from cruds.base_crud import BaseCRUD

from core.users_controller import get_user_manager_context


class ViewsCRUD(BaseCRUD):
    async def get_last_view_by_user(self, user_id: uuid.UUID, entity_id: uuid.UUID, entity_type: str) -> View | None:
        query = select(View).where(
            or_(
                View.user_id == user_id,
                View.user_id.is_(None)
            ),
            View.entity_id == entity_id,
            View.entity_type == entity_type
        ).limit(1)
        result = await self.db.execute(query)
        return result.scalars().first()

    async def create_view(self, user_id: uuid.UUID | None, entity_id: uuid.UUID, entity_type: str, user_agent: str, ip_address: str, created_at: datetime | None = None) -> View:
        custom_vars = {}
        if user_id:
            custom_vars["created_at"] = created_at
        view = await self.create(View(
            user_id=user_id,
            entity_id=entity_id,
            entity_type=entity_type,
            user_agent=user_agent,
            ip_address=ip_address,
            ** custom_vars
        ))
        return view

    async def get_last_view_by_request(self, request: Request, entity_id: uuid.UUID, entity_type: str) -> View | None:
        ip_address = request.client.host
        user_agent = request.headers.get("user-agent", "")
        query = select(View).where(
            View.ip_address == ip_address,
            View.user_agent == user_agent,
            View.entity_id == entity_id,
            View.entity_type == entity_type
        ).order_by(View.created_at.desc()).limit(1)
        result = await self.db.execute(query)
        return result.scalars().first()
