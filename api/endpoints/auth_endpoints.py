from pydantic import BaseModel
import requests
from core.users_controller import auth_backend, fastapi_users, get_jwt_strategy
from schemas.users import UserCreate, UserRead
from core.users_controller import create_user, optional_current_user
from fastapi import APIRouter, Depends, HTTPException, Query
from cruds.users_crud import UsersCRUD
from db.session import get_async_session
from models.user_models import UserRole
from core.config import settings

api_router = APIRouter(prefix="/auth", tags=["auth"])

api_router.include_router(
    fastapi_users.get_auth_router(auth_backend), prefix="/jwt"
)


@api_router.post("/register", response_model=UserRead, status_code=201)
async def register_user(
        new_user: UserCreate, db=Depends(get_async_session),
        current_user=Depends(optional_current_user)):
    users_crud = UsersCRUD(db)
    if await users_crud.get_user_by_email(new_user.email):
        raise HTTPException(
            status_code=400, detail="Пользователь с таким email уже существует")
    if new_user.role in [UserRole.MODERATOR, UserRole.ADMIN] and (not current_user or current_user.role != UserRole.ADMIN):
        raise HTTPException(
            status_code=403, detail="Нет доступа к этой операции")
    user = await create_user(
        email=new_user.email,
        password=new_user.password,
        name=new_user.name,
        role=new_user.role,
    )
    return await users_crud.get_user_by_id(user.id)


class VKAuthParams(BaseModel):
    code: str
    code_verifier: str
    device_id: str
    state: str


@api_router.post("/vk/callback", response_model=UserRead, status_code=201)
async def vk_callback(
        body: VKAuthParams,
        db=Depends(get_async_session),
        current_user=Depends(optional_current_user)):
    response = requests.post(
        "https://id.vk.com/oauth2/auth", data={
            "grant_type": "authorization_code",
            "code_verifier": body.code_verifier,
            "code": body.code,
            "client_id": settings.VK_APP,
            "device_id": body.device_id,
            "state": body.state,
            "redirect_uri": 'https://aggregator.semolik.ru/',


        })

    user_request = requests.post('https://id.vk.com/oauth2/user_info', data={
        "client_id": settings.VK_APP,
        "access_token": response.json()['access_token']
    })
    user = user_request.json()['user']
    vk_user_id = int(user['user_id'])
    db_user = await UsersCRUD(db).get_user_by_vk_id(vk_user_id)
    if db_user:
        response = await auth_backend.login(
            strategy=get_jwt_strategy(),
            user=db_user
        )
    else:
        db_user = await UsersCRUD(db).create_user(
            name=''.join(
                list(filter(None, [user['first_name'], user['last_name']]))),
            email=user['email'] or "",
        )
        await UsersCRUD(db).create_vk_account(
            user=db_user,
            vk_user_id=vk_user_id,
        )
        response = await auth_backend.login(
            strategy=get_jwt_strategy(),
            user=db_user
        )
    return await UsersCRUD(db).get_user_by_id(db_user.id)
