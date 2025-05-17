import uuid
from db.session import AsyncSession
from models.tags_models import Tag
from models.events_models import Event
from sqlalchemy import select
from core.config import settings


async def build_tag_index(session: AsyncSession):
    query = select(Tag.id).order_by(Tag.created_at)
    result = await session.execute(query)
    tags = result.all()
    return {tag_id: idx for idx, (tag_id,) in enumerate(tags)}


async def update_event_tag_vector(session: AsyncSession, event: Event, tag_ids: list[uuid.UUID]):
    tag_index = await build_tag_index(session)
    vector = [0.0] * settings.MAX_TAGS
    for tag_id in tag_ids:
        if tag_id in tag_index:
            vector[tag_index[tag_id]] = 1.0
    event.tag_vector = vector
    await session.commit()
