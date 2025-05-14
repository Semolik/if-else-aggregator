from cruds.counterparties_crud import CounterpartiesCRUD
from schemas.counterparties import CounterpartyInfo
from models.counterparty_models import Counterparty
from db.session import AsyncSession
from models.user_models import User


async def set_counterparty_favorite_status(
    db_counterparty: Counterparty,
    session: AsyncSession,
    current_user: User = None,
    schema=CounterpartyInfo,
):
    event_obj = schema.model_validate(db_counterparty)
    is_favorite = False
    if current_user:
        relation = await CounterpartiesCRUD(session).get_counterparty_favorites_relation(
            counterparty_id=db_counterparty.id,
            user_id=current_user.id
        )
        if relation:
            is_favorite = True
        subscription = await CounterpartiesCRUD(session).get_counterparty_notification_subscription(
            counterparty_id=db_counterparty.id,
            user_id=current_user.id
        )
        event_obj.is_subscribed = True if subscription else False
    event_obj.is_favorite = is_favorite
    return event_obj
