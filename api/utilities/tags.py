from schemas.tags import TagRead
from cruds.tags_crud import TagsCRUD
from models.tags_models import Tag
from models.user_models import User
from db.session import AsyncSession


async def set_tag_favorite_status(
    db_tag: Tag,
    session: AsyncSession,
    current_user: User = None,
    schema=TagRead,
):
    with session.no_autoflush:
        tags_crud = TagsCRUD(session)
        event_obj = schema.model_validate(db_tag)
        is_favorite = False
        if current_user:
            relation = await tags_crud.get_favorite_tag_relation(
                tag_id=db_tag.id,
                user_id=current_user.id
            )
            if relation:
                is_favorite = True
        event_obj.is_favorite = is_favorite
        return event_obj
