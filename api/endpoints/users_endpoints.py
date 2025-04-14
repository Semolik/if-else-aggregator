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
from db.session import get_async_session


api_router = APIRouter(prefix="/users", tags=["users"])


async def update_handler(db, user: User, user_data: UserUpdate, current_user: User):
    users_crud = UsersCRUD(db)
    if not current_user.role == UserRole.ADMIN and current_user.id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа")
    if user_data.role != user.role:
        if current_user.role_equal_or_higher(UserRole.MODERATOR):
            if user.id == current_user.id and user_data.role != UserRole.ADMIN:
                raise HTTPException(
                    status_code=403, detail="Нельзя понизить свой уровень доступа")
        else:
            raise HTTPException(
                status_code=403, detail="Нельзя менять уровень доступа пользователя")
    if user_data.email != user.email and await users_crud.get_user_by_email(user_data.email) is not None:
        raise HTTPException(
            status_code=400, detail="Пользователь с таким email уже существует")

    await users_crud.update_user(user=user, user_data=user_data, update_as_moderator=current_user.role_equal_or_higher(UserRole.MODERATOR))
    return await users_crud.get_user_by_id(user.id)


@api_router.put("/me", response_model=UserRead)
async def update_user_me(
    user: UserUpdate,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    return await update_handler(db=db, user=current_user, user_data=user, current_user=current_user)


@api_router.put("/{user_id}", response_model=UserRead)
async def update_user(
    user: UserUpdate,
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_moderator)
):
    users_crud = UsersCRUD(db)
    db_user = await users_crud.get_user_by_id(user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if current_user.id != db_user.id and current_user.role_equal_or_higher(UserRole.MODERATOR):
        raise HTTPException(status_code=403, detail="Нет доступа")
    return await update_handler(db=db, user=db_user, user_data=user, current_user=current_user)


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


@api_router.delete('/me/avatar', status_code=204)
async def delete_user_image(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    users_crud = UsersCRUD(db)
    await users_crud.delete_user_image(user=current_user)


@api_router.get("/me", response_model=UserRead, name="users:current_user")
async def get_user_me(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    return await UsersCRUD(db).get_user_by_id(current_user.id)


@api_router.get("/search", response_model=List[UserReadShort])
async def search_users(
    query: str = Query(None),
    page: int = Query(1, ge=1),
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    users_crud = UsersCRUD(db)
    users = await users_crud.search_users(query_string=query, page=page)
    users_objects = []
    for user in users:
        user_obj = UserReadShort.model_validate(user).model_dump()
        user_obj['status'] = FriendStatusResponse(
            request_sent=False,
            request_accepted=False,
        ).model_dump()
        if current_user.id != user.id:
            friend_relation = await users_crud.get_friend_relation(
                user_id=current_user.id,
                friend_user_id=user.id
            )
            if friend_relation:
                user_obj['status']['request_sent'] = friend_relation.user_id == current_user.id
                user_obj['status']['request_accepted'] = friend_relation.accepted
        users_objects.append(user_obj)
    return users_objects


@api_router.get('/friends', response_model=List[FriendUser])
async def get_friends(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
    query: str = Query(None),
    page: int = Query(1, ge=1),
):
    users_crud = UsersCRUD(db)
    friends = await users_crud.get_friends(user_id=current_user.id, page=page, query_string=query)
    friends_objects = []
    for friend in friends:
        friend_user = await users_crud.get_friend_relation(
            user_id=current_user.id,
            friend_user_id=friend.id
        )
        user_obj = UserReadShort.model_validate(friend).model_dump()
        user_obj['status'] = FriendStatusResponse(
            request_sent=friend_user.user_id == current_user.id,
            request_accepted=friend_user.accepted,
        ).model_dump()
        friends_objects.append(user_obj)
    return friends_objects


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

    friends_objects = []
    for friend in friends:
        user_obj = UserReadShort.model_validate(friend).model_dump()
        user_obj['status'] = FriendStatusResponse(
            request_sent=invitation_type == "sent",
            request_accepted=False,
        ).model_dump()
        friends_objects.append(user_obj)
    return friends_objects


@api_router.get("/{user_id}", response_model=Union[FriendUser, FriendUserModerator])
async def get_user(
    user_id: uuid.UUID,
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    user = await UsersCRUD(db).get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if current_user.role_equal_or_higher(UserRole.MODERATOR):
        return UserRead.model_validate(user)
    user_obj = UserRead.model_validate(user).model_dump()
    user_obj['status'] = FriendStatusResponse(
        request_sent=False,
        request_accepted=False,
    ).model_dump()
    if current_user.id != user.id:
        friend_relation = await UsersCRUD(db).get_friend_relation(
            user_id=current_user.id,
            friend_user_id=user_id
        )
        if friend_relation:
            user_obj['status'].request_sent = friend_relation.user_id == current_user.id
            user_obj['status'].request_accepted = friend_relation.accepted
    return user_obj
    # return UserReadShort.model_validate(user)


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
    if current_user.id != user.id and current_user.role_equal_or_higher(UserRole.MODERATOR):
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
    return await events_crud.get_user_interested_events(
        user_id=user_id,
        page=page
    )
