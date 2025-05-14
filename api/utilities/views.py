from typing import Literal
import uuid

from fastapi import Request
from cruds.views_crud import ViewsCRUD
from db.session import AsyncSession
from models.views_models import View
from datetime import datetime, timedelta
view_timeout_hours = 24


async def handle_new_view(db_session: AsyncSession, request: Request, user_id: uuid.UUID | None, entity_id: uuid.UUID, entity_type: Literal["counterparty", "event", "category"]):
    if entity_type not in ["counterparty", "event"]:
        raise ValueError(
            "Invalid entity type. Must be one of 'counterparty', 'event', or 'category'.")
    now = datetime.now()
    last_view = await ViewsCRUD(db_session).get_last_view_by_request(
        request=request,
        entity_id=entity_id,
        entity_type=entity_type
    )

    if user_id and not last_view:
        last_view = await ViewsCRUD(db_session).get_last_view_by_user(
            user_id=user_id,
            entity_id=entity_id,
            entity_type=entity_type
        )

    if last_view:
        if last_view.created_at + timedelta(hours=view_timeout_hours) > now:
            return
    await ViewsCRUD(db_session).create_view(
        user_id=user_id,
        entity_id=entity_id,
        entity_type=entity_type,
        user_agent=request.headers.get("user-agent", ""),
        ip_address=request.client.host
    )
