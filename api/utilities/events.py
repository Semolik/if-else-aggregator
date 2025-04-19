from schemas.events import EventRead
from models.events_models import Event
from models.user_models import User
from schemas.events import InterestedStatus
from cruds.events_cruds import EventsCRUD
from db.session import AsyncSession


async def set_event_interested_status(
    db_event: Event,
    session: AsyncSession,
    current_user: User = None,
    schema=EventRead,
):
    with session.no_autoflush:
        events_crud = EventsCRUD(session)
        event_obj = schema.model_validate(db_event)
        interested = False
        visited = False
        if current_user:
            relation = await events_crud.get_interested_event_relation(
                event_id=db_event.id,
                user_id=current_user.id
            )
            if relation:
                interested = True
                visited = relation.visited
        event_obj.interested_status = InterestedStatus(
            interested=interested,
            visited=visited
        )
        return event_obj
