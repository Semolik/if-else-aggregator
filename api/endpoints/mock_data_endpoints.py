from schemas.files import ImageLink
from utilities.files import save_image
from cruds.events_cruds import EventsCRUD
from schemas.events import EventRead, EventReadShort
from models.user_models import User, UserRole
from typing import List, Literal, Union
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from cruds.users_crud import UsersCRUD
from schemas.users import FriendStatusResponse, FriendUser, FriendUserModerator, UserUpdate, UserRead, UserReadShort
from core.users_controller import current_admin, current_moderator, current_user
from db.session import get_async_session, AsyncSession
from core.users_controller import create_user
from string import ascii_letters
import random
api_router = APIRouter(prefix="/mock-data", tags=["mock"])


@api_router.post(
    "/users",
    response_model=UserRead,
    status_code=201,
)
async def create_users(
    count: int = Query(1, ge=1, le=100),
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_user),
) -> UserRead:
    """
    Create mock users.
    """
    crud = UsersCRUD(db)
    users = []
    for _ in range(count):
        try:
            email = ''.join(random.choices(
                ascii_letters, k=10)) + '@example.com'
            password = ''.join(random.choices(ascii_letters, k=10))
            name = 'mock_generate'+''.join(random.choices(ascii_letters, k=10))
            new_user = await create_user(email, password, name, UserRole.USER)
            match random.randint(1, 2):
                case 1:
                    relation = await crud.create_friend_relation(user_id=new_user.id, friend_user_id=current_user.id)
                case 2:
                    relation = await crud.create_friend_relation(user_id=current_user.id, friend_user_id=new_user.id)
            if random.randint(1, 2) == 1:
                relation.accepted = True
                await crud.update(relation)
            users.append(new_user)
        except Exception as e:
            print(f"Error creating user: {e}")
    return users
