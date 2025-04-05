from fastapi_users.authentication import Authenticator
from fastapi_users.authentication.authenticator import name_to_variable_name, name_to_strategy_variable_name, EnabledBackendsDependency
from typing import Optional, Sequence, Tuple
from fastapi import HTTPException, status
from fastapi_users import models
from fastapi_users.authentication.backend import AuthenticationBackend
from fastapi_users.authentication.strategy import Strategy
from fastapi_users.manager import BaseUserManager
from sqlalchemy import select
from makefun import with_signature

from models.user_models import UserRole, is_role_compatible
from models.counterparty_models import Counterparty, CounterpartyRequest
from db.session import get_async_session_context

# метод определения подходимости уровня роли


class CustomAuthenticator(Authenticator):
    def current_user(
        self,
        optional: bool = False,
        organizer: bool = False,
        moderator: bool = False,
        admin: bool = False,
        get_enabled_backends: Optional[EnabledBackendsDependency] = None,
    ):

        signature = self._get_dependency_signature(get_enabled_backends)

        @with_signature(signature)
        async def current_user_dependency(*args, **kwargs):
            user, _ = await self._authenticate(
                *args,
                optional=optional,
                organizer=organizer,
                moderator=moderator,
                admin=admin,
                **kwargs,
            )
            return user

        return current_user_dependency

    async def _authenticate(
        self,
        *args,
        user_manager: BaseUserManager[models.UP, models.ID],
        optional: bool = False,
        organizer: bool = False,
        moderator: bool = False,
        admin: bool = False,
        **kwargs,
    ) -> Tuple[Optional[models.UP], Optional[str]]:
        user: Optional[models.UP] = None
        token: Optional[str] = None
        enabled_backends: Sequence[AuthenticationBackend] = kwargs.get(
            "enabled_backends", self.backends
        )

        for backend in self.backends:
            if backend in enabled_backends:
                token = kwargs[name_to_variable_name(backend.name)]
                strategy: Strategy[models.UP, models.ID] = kwargs[
                    name_to_strategy_variable_name(backend.name)
                ]
                if token is not None:
                    user = await strategy.read_token(token, user_manager)
                    if user:
                        break

        if not user and not optional:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Необходима авторизация"
            )

        # Определяем минимальный требуемый уровень прав
        required_role = UserRole.USER
        if organizer:
            required_role = UserRole.ORGANIZER
        elif moderator:
            required_role = UserRole.MODERATOR
        elif admin:
            required_role = UserRole.ADMIN

        # Проверяем, имеет ли пользователь достаточные права
        if user and not is_role_compatible(user.role, required_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для выполнения операции",
            )

        # Дополнительная проверка для организаторов
        if organizer and user.role == UserRole.ORGANIZER:
            async with get_async_session_context() as session:
                has_accepted_counterparty = await session.execute(
                    select(Counterparty).join(CounterpartyRequest,
                                              CounterpartyRequest.counterparty_id == Counterparty.id)
                    .where(
                        Counterparty.user_id == user.id, CounterpartyRequest.accepted == True
                    )
                )
                if not has_accepted_counterparty.scalars().first():
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="У вас нет аккредитованного контрагента",
                    )

        return user, token
