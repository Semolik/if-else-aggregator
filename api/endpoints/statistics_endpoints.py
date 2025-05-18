from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query

from core.users_controller import current_moderator
from db.session import get_async_session
from core.config import settings


api_router = APIRouter(
    prefix="/statistics", tags=["statistics"], dependencies=[Depends(current_moderator)])


# @api_router.get("/cities", response_model=List[str])
