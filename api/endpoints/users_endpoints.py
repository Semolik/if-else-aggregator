from pydantic import BaseModel

from schemas.files import ImageLink
from utilities.files import save_image
from cruds.events_cruds import EventsCRUD
from schemas.events import EventRead, EventReadShort, InterestedStatus
from models.user_models import User, UserRole
from typing import List, Literal, Union
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from cruds.users_crud import UsersCRUD
from schemas.users import FriendStatusResponse, FriendUser, FriendUserModerator, UserReadShortRegistration, UserUpdate, UserRead, UserReadShort
from core.users_controller import current_admin, current_moderator, current_user, get_user_manager, optional_current_user
from db.session import get_async_session


async def set_event_info(
    db_event,
    session,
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
        event_obj.interested_status = InterestedStatus(
            interested=interested
        )
        return event_obj

api_router = APIRouter(prefix="/users", tags=["users"])


async def build_friend_object(
    user: User,
    current_user: User,
    db,
    userModel=UserReadShort,
) -> dict:
    user_obj = userModel.model_validate(user).model_dump()
    user_obj['status'] = FriendStatusResponse(
        request_sent=False,
        request_accepted=False,
        request_sent_by_me=False
    ).model_dump()

    if current_user and current_user.id != user.id:
        friend_relation = await UsersCRUD(db).get_friend_relation(
            user_id=current_user.id,
            friend_user_id=user.id
        )
        if friend_relation:
            user_obj['status']['request_sent_by_me'] = (
                friend_relation.user_id == current_user.id)
            user_obj['status']['request_sent'] = True
            user_obj['status']['request_accepted'] = friend_relation.accepted

        else:
            incoming_friend_relation = await UsersCRUD(db).get_friend_relation(
                user_id=user.id,
                friend_user_id=current_user.id
            )

            if incoming_friend_relation:
                user_obj['status']['request_sent'] = True
                user_obj['status']['request_sent_by_me'] = False
                user_obj['status']['request_accepted'] = incoming_friend_relation.accepted

    return user_obj


async def update_handler(db, user: User, user_data: UserUpdate, current_user: User, user_manager):
    users_crud = UsersCRUD(db)
    is_verified = user.is_verified
    if current_user.id != user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    if user_data.role != user.role:
        if current_user.role_equal_or_higher(UserRole.MODERATOR):
            if user.id == current_user.id and user_data.role != UserRole.ADMIN:
                raise HTTPException(
                    status_code=403, detail="Нельзя понизить свой уровень доступа")
        else:
            raise HTTPException(
                status_code=403, detail="Нельзя менять уровень доступа пользователя")
    if user_data.email != user.email:
        if await users_crud.get_user_by_email(user_data.email) is not None:
            raise HTTPException(
                status_code=400, detail="Пользователь с таким email уже существует")
        is_verified = False
    if not is_verified and user_data.use_2fa:
        raise HTTPException(
            status_code=400, detail="Пользователь не может включить 2FA без верификации")

    await users_crud.update_user(user=user, user_data=user_data, update_as_moderator=current_user.role_equal_or_higher(UserRole.MODERATOR), is_verified=is_verified)
    return await users_crud.get_user_by_id(user.id)


@api_router.put("/me", response_model=UserRead)
async def update_user_me(
    user: UserUpdate,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
    user_manager=Depends(get_user_manager)
):
    return await update_handler(db=db, user=current_user, user_data=user, current_user=current_user, user_manager=user_manager)


@api_router.put("/{user_id}", response_model=UserRead)
async def update_user(
    user: UserUpdate,
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_moderator),
    user_manager=Depends(get_user_manager)
):
    users_crud = UsersCRUD(db)
    db_user = await users_crud.get_user_by_id(user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if current_user.id != db_user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    return await update_handler(db=db, user=db_user, user_data=user, current_user=current_user, user_manager=user_manager)


@api_router.put('/me/avatar', response_model=ImageLink)
async def update_user_image(
    userPicture: UploadFile = File(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    db_image = await save_image(
        db=db,
        upload_file=userPicture,
    )
    users_crud = UsersCRUD(db)
    await users_crud.update_user_image(
        user=current_user,
        image_id=db_image.id
    )
    return db_image


@api_router.put('/{user_id}/avatar', response_model=ImageLink)
async def update_user_image(
    user_id: uuid.UUID,
    userPicture: UploadFile = File(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    if current_user.id != user_id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    db_image = await save_image(
        db=db,
        upload_file=userPicture,
    )
    users_crud = UsersCRUD(db)
    await users_crud.update_user_image(
        user=current_user,
        image_id=db_image.id
    )
    return db_image


@api_router.delete('/me/avatar', status_code=204)
async def delete_user_image(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    users_crud = UsersCRUD(db)
    await users_crud.delete_user_image(user=current_user)


@api_router.delete('/{user_id}/avatar', status_code=204)
async def delete_user_image(
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    if current_user.id != user_id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    users_crud = UsersCRUD(db)
    await users_crud.delete_user_image(user=current_user)


@api_router.get("/me", response_model=UserRead, name="users:current_user")
async def get_user_me(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    return await UsersCRUD(db).get_user_by_id(current_user.id)


@api_router.get("/search", response_model=List[FriendUser])
async def search_users(
    query: str = Query(None),
    page: int = Query(1, ge=1),
    for_friends: bool = Query(False),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    users_crud = UsersCRUD(db)
    users = await users_crud.search_users(query_string=query, page=page, for_friends=for_friends, current_user_id=current_user.id)
    return [await build_friend_object(user, current_user, db) for user in users]


@api_router.get('/friends', response_model=List[FriendUser])
async def get_friends(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
    query: str = Query(None),
    page: int = Query(1, ge=1),
):
    users_crud = UsersCRUD(db)
    friends = await users_crud.get_friends(user_id=current_user.id, page=page, query_string=query)
    return [await build_friend_object(friend, current_user, db) for friend in friends]


@api_router.get('/friends/session-status/{session_id}', response_model=List[UserReadShortRegistration])
async def get_friends_session_status(
    session_id: uuid.UUID,
    db=Depends(get_async_session),
    query_string: str = Query(None),
    page: int = Query(1, ge=1),
    current_user: User = Depends(current_user),
):
    events_crud = EventsCRUD(db)
    event_session = await events_crud.get_event_session_by_id(session_id)
    if not event_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    registrations = await events_crud.get_event_session_registered_friends(
        session_id=session_id,
        user_id=current_user.id,
        query_string=query_string,
        page=page,
    )
    return registrations


@api_router.get('/friends/invitations', response_model=List[FriendUser])
async def get_friends_invitations(
    db=Depends(get_async_session),
    query: str = Query(None),
    invitation_type: Literal["sent", "received"] = Query("received"),
    current_user: User = Depends(current_user),
    page: int = Query(1, ge=1),
):
    users_crud = UsersCRUD(db)
    friends = await users_crud.get_friends_invites(
        user_id=current_user.id,
        query_string=query,
        page=page,
        from_user=invitation_type == "sent",
    )

    return [await build_friend_object(friend, current_user, db) for friend in friends]


@api_router.get('/moderators', response_model=List[UserReadShort])
async def get_moderators(
    db=Depends(get_async_session),
    query: str = Query(None),
    current_user: User = Depends(current_moderator),
):
    users_crud = UsersCRUD(db)
    moderators = await users_crud.get_moderators(
        search_string=query,
    )
    return moderators


@api_router.get("/{user_id}", response_model=FriendUser)
async def get_user(
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(optional_current_user),
):
    user = await UsersCRUD(db).get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return await build_friend_object(user, current_user, db)


@api_router.get("/{user_id}/full", response_model=FriendUserModerator)
async def get_user_full(
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_moderator),
):
    user = await UsersCRUD(db).get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return await build_friend_object(user, current_user, db, userModel=UserRead)


@api_router.post("/{user_id}/friend-status", response_model=FriendStatusResponse)
async def set_friend_status(
    user_id: uuid.UUID,
    status: bool = Query(...),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    """
    Установить статус дружбы с пользователем.

    - Если status=True - отправить заявку на дружбу или принять существующую
    - Если status=False - отклонить заявку или удалить из друзей

    Обрабатывает также случай, когда от другого пользователя уже пришла заявка
    """
    users_crud = UsersCRUD(db)

    user = await users_crud.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if current_user.id == user.id:
        raise HTTPException(
            status_code=400, detail="Нельзя добавить себя в друзья")

    result = await users_crud.handle_friend_request(
        user_id=current_user.id,
        friend_user_id=user_id,
        status=status
    )

    return result


@api_router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    users_crud = UsersCRUD(db)
    user = await users_crud.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if current_user.id != user.id and not current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    await users_crud.delete(user)


@api_router.get('/{user_id}/events', response_model=List[EventRead])
async def get_user_interested_events(
    user_id: uuid.UUID,
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    users_crud = UsersCRUD(db)
    user = await users_crud.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    users_is_friends = await users_crud.users_is_friends(
        user_id=current_user.id,
        friend_user_id=user_id
    )

    if user.events_private and current_user.id != user_id and not users_is_friends:
        raise HTTPException(
            status_code=403, detail="Нет доступа к мероприятиям пользователя")
    events_crud = EventsCRUD(db)
    events = await events_crud.get_user_interested_events(
        user_id=user_id,
        page=page
    )
    return [await set_event_info(
        db_event=event,
        session=db,
        current_user=current_user,
    ) for event in events]
