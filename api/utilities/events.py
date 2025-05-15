from os import getenv
from cruds.tags_crud import TagsCRUD
from schemas.events import EventRead
from models.events_models import Event
from models.user_models import User
from schemas.events import InterestedStatus
from cruds.events_cruds import EventsCRUD
from db.session import AsyncSession


async def set_event_info(
    db_event: Event,
    session: AsyncSession,
    current_user: User = None,
    schema=EventRead,
):
    with session.no_autoflush:
        events_crud = EventsCRUD(session)
        event_obj = schema.model_validate(db_event)
        interested = False
        if current_user:
            relation = await events_crud.get_interested_event_relation(
                event_id=db_event.id,
                user_id=current_user.id
            )
            if relation:
                interested = True

            for index, tag in enumerate(event_obj.tags):
                event_obj.tags[index].is_favorite = bool(await TagsCRUD(session).get_favorite_tag_relation(
                    tag_id=tag.id,
                    user_id=current_user.id
                ))
        event_obj.interested_status = InterestedStatus(
            interested=interested
        )
        return event_obj


def get_event_link(event_id: int) -> str:
    return f"{getenv('HOST')}/events/{event_id}"


def get_session_link(session_id: int) -> str:
    return f"{getenv('HOST')}/lk/sessions/{session_id}/registrations"
