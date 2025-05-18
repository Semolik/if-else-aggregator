import io
from typing import Tuple
import uuid
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
import requests
from models.files_models import Image
from utilities.files import get_image_path
from cruds.base_crud import BaseCRUD
from core.users_controller import LoginData, MFALogin, auth_backend, fastapi_users, get_jwt_strategy
from schemas.users import UserCreate, UserRead
from core.users_controller import create_user, optional_current_user, get_user_manager, UserManager
from fastapi import APIRouter, Depends, HTTPException, Query, logger
from cruds.users_crud import UsersCRUD
from db.session import get_async_session
from models.user_models import User, UserRole
from core.config import settings
from PIL import Image as PillowImage
from fastapi import Request
from fastapi import status
from fastapi.logger import logger
from core.users_controller import auth_backend as backend, fastapi_users
from fastapi_users.authentication import Strategy
from fastapi_users.router.common import ErrorCode, ErrorModel
from datetime import datetime, timezone


class VKAuthParams(BaseModel):
    code: str
    code_verifier: str
    device_id: str
    state: str


api_router = APIRouter(prefix="/auth", tags=["auth"])
api_router.include_router(
    fastapi_users.get_reset_password_router(),
)
get_current_user_token = fastapi_users.authenticator.current_user_token(
    active=True, verified=False
)


@api_router.post(
    "/jwt/login",
    name=f"auth:{backend.name}.login",
)
async def login(
    request: Request,
    credentials: OAuth2PasswordRequestForm = Depends(),
    user_manager=Depends(get_user_manager),
    strategy: Strategy[User, uuid.UUID] = Depends(backend.get_strategy),
    db=Depends(get_async_session),
):
    users_crud = UsersCRUD(db)
    user_agent = request.headers.get("user-agent")
    ip_address = request.client.host
    finger_print_block = await users_crud.get_fingerprint_block(
        ip=ip_address,
        user_agent=user_agent,
    )
    now = datetime.now()

    if finger_print_block:
        delta = finger_print_block.expiration_date - now
        minutes_left = int(delta.total_seconds() // 60) + \
            1 if delta.total_seconds() > 0 else 0

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Попробуйте авторизоваться через {minutes_left} мин."
        )
    login_user = await users_crud.get_user_by_email(
        email=credentials.username)

    login_block = await users_crud.get_login_block(
        user_id=login_user.id) if login_user else None
    if login_block:
        delta = login_block.expiration_date - now
        minutes_left = int(delta.total_seconds() // 60) + \
            1 if delta.total_seconds() > 0 else 0

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Попробуйте авторизоваться через {minutes_left} мин."
        )
    user = await user_manager.authenticate(credentials)
    if user is None or not user.is_active:

        await users_crud.create_failed_login_attempt(
            user_id=login_user.id if login_user else None,
            ip=ip_address,
            user_agent=user_agent,
        )
        last_fingerprint_block = await users_crud.get_last_fingerprint_block(
            ip=ip_address,
            user_agent=user_agent,
        )
        last_login_block = await users_crud.get_last_login_block(
            user_id=login_user.id if login_user else None)
        login_attempts_count = await users_crud.get_failed_login_attempts_count(
            ip=ip_address,
            user_agent=user_agent,
        )
        if login_attempts_count > settings.MAX_FAILED_LOGIN_ATTEMPTS or last_fingerprint_block or last_login_block:
            new_duration = await users_crud.add_to_blacklist(
                ip=ip_address,
                user_agent=user_agent,
                user_id=login_user.id if login_user else None,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Авторизация заблокирована на {new_duration} мин."
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorCode.LOGIN_BAD_CREDENTIALS,
        )
    if user:
        await users_crud.remove_failed_login_attempts(
            ip=ip_address,
            user_agent=user_agent,
        )
        await users_crud.remove_fingerprint_block(
            ip=ip_address,
            user_agent=user_agent,
        )
        await users_crud.remove_login_block(
            user_id=user.id
        )
    response = await backend.login(strategy, user)
    await user_manager.on_after_login(user, request, response)
    return response


@api_router.post(
    "/jwt/logout", name=f"auth:{backend.name}.logout"
)
async def logout(
    user_token: Tuple[User, str] = Depends(get_current_user_token),
    strategy: Strategy[User, uuid.UUID] = Depends(backend.get_strategy),
):
    user, token = user_token
    return await backend.logout(strategy, user, token)


api_router.include_router(
    fastapi_users.get_verify_router(UserRead)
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


@api_router.post("/login_mfa")
async def login_mfa(
    request: Request,
    mfa_login: MFALogin,
    user_manager: UserManager = Depends(get_user_manager),
    strategy=Depends(auth_backend.get_strategy),
):
    user = await user_manager.authenticate_mfa(
        loginData=mfa_login,
    )

    response = await auth_backend.login(strategy, user)
    await user_manager.on_after_login(user, request, response)
    return response


@api_router.post(
    "/request_mfa",
    status_code=204,
)
async def request_mfa(
    email: str = Query(...),
    user_manager: UserManager = Depends(get_user_manager),
    current_user=Depends(optional_current_user),
    db=Depends(get_async_session),

):
    if current_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Вы уже авторизованы",
        )

    users_crud = UsersCRUD(db)
    user = await users_crud.get_user_by_email(email=email)
    if user:
        await user_manager.request_2fa(
            user=user,
        )


@api_router.post("/vk/callback")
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
            "redirect_uri": settings.HOST,
        })
    if response.json().get('error'):
        logger.error(f"VK auth error: {response.json()}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Ошибка авторизации'
        )
    user_request = requests.post('https://id.vk.com/oauth2/user_info', data={
        "client_id": settings.VK_APP,
        "access_token": response.json()['access_token']
    })
    user = user_request.json()['user']
    vk_user_id = int(user['user_id'])
    db_user = await UsersCRUD(db).get_user_by_vk_id(vk_user_id)
    if not db_user:

        db_user = await UsersCRUD(db).create_user(
            name=' '.join(
                list(filter(None, [user['first_name'], user['last_name']]))),
            email=user['email'] or None,  is_verified=bool(user['email'])
        )
        await UsersCRUD(db).create_vk_account(
            user=db_user,
            vk_user_id=vk_user_id,
        )
        avatar_url = user['avatar']
        if avatar_url:
            image_response = requests.get(avatar_url)
            if image_response.status_code == 200:
                original_file_name = "image.jpg"
                buf = io.BytesIO(image_response.content)
                buf.name = original_file_name

                image = PillowImage.open(buf)
                image.thumbnail((2000, 2000))
                image_model = await BaseCRUD(db).create(Image())
                image_path = get_image_path(image=image_model)
                image.save(image_path)
                await UsersCRUD(db).update_user_image(
                    user=db_user,
                    image_id=image_model.id
                )
    response = await auth_backend.login(
        strategy=get_jwt_strategy(),
        user=db_user
    )
    return response
