import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from cruds.tags_crud import TagsCRUD
from core.users_controller import current_user, current_moderator, current_organizer
from db.session import get_async_session
from models.tags_models import Tag
from models.user_models import User


api_router = APIRouter(prefix="/search", tags=["search"])
