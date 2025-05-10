from datetime import datetime
from typing import List, Literal
from endpoints.events_invitations_endpoints import build_event_invitation_object
from cruds.users_crud import UsersCRUD
from schemas.events_invitations import EventInvitationRead
from cruds.events_cruds import EventsCRUD
from schemas.events import EventSessionRead, EventSessionRegistration, EventSessionRegistrationFull, EventSessionUpdate
from models.user_models import User
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from core.users_controller import current_user, optional_current_user, current_organizer
from db.session import get_async_session
api_router = APIRouter(
    prefix="/events/sessions/registrations", tags=["events_sessions_registrations"])
