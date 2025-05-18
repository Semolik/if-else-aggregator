
from datetime import datetime, timedelta

import random
from fastapi_users.authentication import CookieTransport
from pydantic import BaseModel
from fastapi_users.jwt import generate_jwt, decode_jwt
from sqlalchemy import select

from cruds.mfa_crud import MFACRUD
from core.authenticator import CustomAuthenticator
from schemas.users import UserCreate, UserCreateSuperuser
import uuid
from typing import Optional
import contextlib
from fastapi import Depends, HTTPException, Request
from fastapi_users import BaseUserManager, FastAPIUsers, UUIDIDMixin
from fastapi import status
from fastapi_users.authentication import (
    AuthenticationBackend,
    JWTStrategy,
)
import jwt
from fastapi_users.exceptions import UserAlreadyExists, UserInactive, InvalidID, InvalidResetPasswordToken
from fastapi_users.db import SQLAlchemyUserDatabase
from models.user_models import User, UserRole
from mail.conf import conf
from fastapi_mail import FastMail, MessageSchema, MessageType
from db.session import get_async_session, AsyncSession, get_async_session_context
from core.config import settings
import secrets
from fastapi.logger import logger


class LoginData(BaseModel):
    username: str
    password: str


class MFALogin(LoginData):
    mfa_token: int


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, User)


class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    reset_password_token_secret = settings.SECRET
    verification_token_secret = settings.SECRET

    async def forgot_password(
        self,  user: User, request: Optional[Request] = None
    ) -> None:

        if not user.is_active:
            raise UserInactive()

        token_data = {
            "sub": str(user.id),
            "password_fgpt": self.password_helper.hash(user.hashed_password if user.hashed_password else secrets.token_urlsafe(16)),
            "aud": self.reset_password_token_audience,
        }
        token = generate_jwt(
            token_data,
            self.reset_password_token_secret,
            self.reset_password_token_lifetime_seconds,
        )
        await self.on_after_forgot_password(user, token, request)

    async def reset_password(
        self, token: str, password: str, request: Optional[Request] = None
    ):

        try:
            data = decode_jwt(
                token,
                self.reset_password_token_secret,
                [self.reset_password_token_audience],
            )
        except jwt.PyJWTError:
            raise InvalidResetPasswordToken()

        try:
            user_id = data["sub"]
            password_fingerprint = data["password_fgpt"]
        except KeyError:
            raise InvalidResetPasswordToken()

        try:
            parsed_id = self.parse_id(user_id)
        except InvalidID:
            raise InvalidResetPasswordToken()

        user = await self.get(parsed_id)
        if user.hashed_password:
            valid_password_fingerprint, _ = self.password_helper.verify_and_update(
                user.hashed_password, password_fingerprint
            )
            if not valid_password_fingerprint:
                raise InvalidResetPasswordToken()

        if not user.is_active:
            raise UserInactive()

        updated_user = await self._update(user, {"password": password})

        await self.on_after_reset_password(user, request)

        return updated_user

    async def authenticate(self, *args, not_send_2fa=False, **kwargs) -> Optional[User]:

        user = await super().authenticate(*args, **kwargs)

        if user and user.use_2fa:
            async with get_async_session_context() as session:
                mfa_crud = MFACRUD(session)
                await mfa_crud.clear_expired_mfa_codes()
                if not not_send_2fa and not await mfa_crud.user_has_mfa_code(user):
                    await self.request_2fa(user)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail={
                        "error": "MFA_REQUIRED",
                    }
                )
        return user

    async def authenticate_mfa(
        self,
        loginData: MFALogin,
        **kwargs,
    ):
        async with get_async_session_context() as session:
            mfa_crud = MFACRUD(session)
            await mfa_crud.clear_expired_mfa_codes()
            user = (await session.execute(
                select(User).where(
                    User.email == loginData.username
                )
            )).scalars().first()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Неверный логин или пароль"
                )
            code = await mfa_crud.get_mfa_code(user=user, code=loginData.mfa_token)
            if code:
                await mfa_crud.delete(code)
                user = await super().authenticate(loginData, **kwargs)
                if user:
                    print(
                        f"User {user.id} has successfully logged in with MFA.")
                    return user
                else:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Неверный логин или пароль"
                    )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный код 2FA"
            )

    async def request_2fa(self, user: User) -> int | None:
        print(
            f"User {user.id} has requested 2FA. Is {'' if user.is_verified else 'not'} verified")
        if not user.is_verified:
            return
        async with get_async_session_context() as session:
            mfa_code = random.randint(100000, 999999)
            mfa_code_expires = datetime.now() + timedelta(minutes=5)
            mfa_crud = MFACRUD(session)
            await mfa_crud.create_mfa_code(user=user, code=mfa_code, expires_at=mfa_code_expires)
        message = MessageSchema(
            subject='Код подтверждения',
            recipients=[user.email],
            template_body={
                'title': 'Код подтверждения',
                'text': f'''<p>Здравствуйте, {user.name}</p>
                            <p>
                                Для подтверждения вашей учетной записи, пожалуйста, введите код ниже:
                            </p>
                            <p>
                                Код: {mfa_code}
                            </p>
                            <p>
                                Код действителен в течение 5 минут.
                            </p>
                            <p>
                                Если вы не запрашивали 2FA, пожалуйста, проигнорируйте это сообщение.
                            </p>'''
            },
            subtype=MessageType.html
        )
        try:
            fm = FastMail(conf)
            await fm.send_message(message, template_name='default.html')
        except Exception as e:
            print(e)
        return mfa_code

    async def on_after_register(self, user: User, request: Optional[Request] = None):
        print(f"User {user.id} has registered.")
        if not user.is_verified:
            await self.request_verify(user=user, request=request)

    async def on_after_forgot_password(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        print(
            f'Пользователь {user.id} запросил сброс пароля, верифицирован ли он: {user.is_verified}')
        if not user.is_verified:
            return
        message = MessageSchema(
            subject='Сброс пароля',
            recipients=[user.email],
            template_body={
                'title': 'Сброс пароля',
                'text': f'''<p>Здравствуйте, {user.name}</p>
                            <p>
                                Вы получили это письмо, так
                                как был запрошен сброс
                                пароля для вашей учетной
                                записи. Если вы не
                                запрашивали сброс пароля,
                                пожалуйста, проигнорируйте
                                это сообщение.
                            </p>
                            <p>
                                Никогда не предоставляйте
                                свои учетные данные и не
                                переходите по незнакомым
                                ссылкам.
                            </p>
                            <a
                                href="{settings.HOST}/reset-password?token={token}"
                                class="btn btn-primary"
                                target="_blank"
                            >
                                Сбросить пароль
                            </a>'''
            },
            subtype=MessageType.html
        )
        try:
            fm = FastMail(conf)
            await fm.send_message(message, template_name='default.html')
        except Exception as e:
            print(e)

    async def on_after_request_verify(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        print(f'Пользователь {user.id} запросил верификацию')
        message = MessageSchema(
            subject='Подтверждение почты',
            recipients=[user.email],
            template_body={
                'title': 'Подтверждение почты',
                'text': f'''<p>Здравствуйте, {user.name}</p>
                            <p>
                                Для подтверждения вашей учетной записи, пожалуйста, нажмите на кнопку ниже:
                            </p>
                            <a
                                href="{settings.HOST}/verify-email?token={token}"
                                class="btn btn-primary"
                                target="_blank"
                            >
                                Подтвердить почту
                            </a>'''
            },
            subtype=MessageType.html
        )
        try:
            fm = FastMail(conf)
            await fm.send_message(message, template_name='default.html')
        except Exception as e:
            print(e)


async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield UserManager(user_db)


cookie_transport = CookieTransport(
    cookie_max_age=3600, cookie_domain=settings.COOKIE_DOMAIN)


def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=settings.SECRET, lifetime_seconds=3600)


auth_backend = AuthenticationBackend(
    name="jwt",
    transport=cookie_transport,
    get_strategy=get_jwt_strategy,
)


class CustomFastAPIUsers(FastAPIUsers[User, uuid.UUID]):
    def __init__(
        self,
    ):
        self.authenticator = CustomAuthenticator(
            [auth_backend], get_user_manager)
        self.get_user_manager = get_user_manager
        self.current_user = self.authenticator.current_user


fastapi_users = CustomFastAPIUsers()

current_organizer = fastapi_users.current_user(organizer=True)
current_moderator = fastapi_users.current_user(moderator=True)
current_admin = fastapi_users.current_user(admin=True)
optional_current_user = fastapi_users.current_user(optional=True)
current_user = fastapi_users.current_user()
get_user_db_context = contextlib.asynccontextmanager(get_user_db)
get_user_manager_context = contextlib.asynccontextmanager(get_user_manager)


async def create_user(email: str, password: str, name: str, role: UserRole = UserRole.USER, is_verified: bool = False):
    try:
        async with get_async_session_context() as session:
            async with get_user_db_context(session) as user_db:
                async with get_user_manager_context(user_db) as user_manager:
                    db_user = await user_manager.create(
                        UserCreateSuperuser(
                            email=email,
                            password=password,
                            name=name,
                            role=role,
                            is_verified=is_verified
                        )
                    )
                    return db_user
    except UserAlreadyExists:
        print(f"User {email} already exists")


async def get_user_by_id(id: uuid.UUID):
    async with get_async_session_context() as session:
        async with get_user_db_context(session) as user_db:
            async with get_user_manager_context(user_db) as user_manager:
                return await user_manager.get(id)
