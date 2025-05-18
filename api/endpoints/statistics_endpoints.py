from fastapi import APIRouter, Depends

from schemas.statistics import Statistics
from core.users_controller import current_moderator
from db.session import get_async_session
from cruds.stats_crud import StatsCRUD

api_router = APIRouter(
    prefix="/statistics", tags=["statistics"], dependencies=[Depends(current_moderator)])


@api_router.get("", response_model=Statistics)
async def get_users_statistics(
    session=Depends(get_async_session),

):
    return await StatsCRUD(session).get_statistics()
