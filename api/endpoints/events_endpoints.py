from typing import List
from cruds.users_crud import UsersCRUD
from utilities.files import validate_content_length, save_file
from models.user_models import User, UserRole
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, Form
from core.users_controller import current_admin, current_moderator, current_user
from db.session import get_async_session
from cruds.counterparties_crud import CounterpartiesCRUD


api_router = APIRouter(
    prefix="/events", tags=["event"])
