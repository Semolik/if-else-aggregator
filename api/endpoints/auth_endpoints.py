import io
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
from models.user_models import UserRole
from core.config import settings
from PIL import Image as PillowImage
from fastapi import Request
from fastapi import status
from fastapi.logger import logger


class VKAuthParams(BaseModel):
    code: str
    code_verifier: str
    device_id: str
    state: str


api_router = APIRouter(prefix="/auth", tags=["auth"])
api_router.include_router(
    fastapi_users.get_reset_password_router(),
)
api_router.include_router(
    fastapi_users.get_auth_router(auth_backend), prefix="/jwt"
)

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
    login_data: LoginData,
    user_manager: UserManager = Depends(get_user_manager),
    current_user=Depends(optional_current_user),
):
    if current_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Вы уже авторизованы",
        )
    user = await user_manager.authenticate(
        login_data,
        not_send_2fa=True,
    )
    user = await user_manager.request_2fa(
        user=user,
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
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
