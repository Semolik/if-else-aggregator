from datetime import datetime, timedelta
import uuid
from sqlalchemy import and_, delete, func, or_, select, update
from models.files_models import Image
from cruds.base_crud import BaseCRUD
from models.user_models import FailedLoginAttempt, FingerprintBlock, LoginBlock, MFACode, User
from schemas.users import FriendStatusResponse, UserUpdate
from core.users_controller import get_user_manager_context
from models.user_models import UserRole, User, FriendRelation, VkOauthAccount
from models.counterparty_models import Counterparty
from sqlalchemy.orm import selectinload
from core.config import settings


class UsersCRUD(BaseCRUD):
    async def get_user_by_id(self, user_id: uuid.UUID) -> User:
        query = await self.db.execute(select(User).where(User.id == user_id).options(
            selectinload(User.image)
        ))
        return query.scalars().first()

    async def search_users(self, query_string: str = None, page: int = 1, page_size: int = settings.user_endpoints_users_count, for_friends: bool = False, current_user_id: uuid.UUID = None) -> list[User]:
        end = page * page_size
        start = end - page_size
        query = select(User)
        if query_string:
            query = query.where(User.name.ilike(f"%{query_string}%"))
        if for_friends:
            query = query.outerjoin(
                FriendRelation,
                or_(
                    and_(FriendRelation.user_id == current_user_id,
                         FriendRelation.friend_user_id == User.id),
                    and_(FriendRelation.friend_user_id == current_user_id,
                         FriendRelation.user_id == User.id)
                )
            ).where(FriendRelation.id == None)
            query = query.where(User.id != current_user_id)

        query = query.options(selectinload(User.image)).order_by(
            User.name).slice(start, end)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_user_by_email(self, email: str) -> User:
        user = select(User).where(User.email == email).options(
            selectinload(User.image)
        )
        result = await self.db.execute(user)
        return result.scalars().first()

    async def update_user_image(
            self,
            user: User,
            image_id: uuid.UUID
    ) -> User:
        if user.image_id:
            tmp_id = user.image_id
            user.image_id = None
            await self.update(user)
            await self.db.execute(
                delete(Image).where(Image.id == tmp_id))
        user.image_id = image_id
        user = await self.update(user)
        return user

    async def delete_user_image(self, user: User) -> User:
        if user.image_id:
            tmp_id = user.image_id
            user.image_id = None
            await self.update(user)
            await self.db.execute(
                delete(Image).where(Image.id == tmp_id))
        return user

    async def update_user_role(self, user: User, role: UserRole) -> User:
        user.role = role
        user = await self.update(user)
        return user

    async def update_user(self, user: User, user_data: UserUpdate, update_as_moderator: bool = False, is_verified: bool = False) -> User:
        if update_as_moderator:
            user.role = user_data.role
        user.name = user_data.name
        user.email = user_data.email
        user.events_private = user_data.events_private
        user.phone = user_data.phone
        user.use_2fa = user_data.use_2fa
        if user_data.password:
            async with get_user_manager_context(self.db) as user_manager:
                user.hashed_password = user_manager.password_helper.hash(
                    user_data.password)
        user.is_verified = is_verified
        user = await self.update(user)

        return user

    async def has_admin(self) -> bool:
        query = await self.db.execute(select(User).where(User.role == UserRole.ADMIN))
        return query.scalar() is not None

    async def user_has_accepted_counterparty(self, user: User) -> bool:
        query = await self.db.execute(
            select(Counterparty).where(Counterparty.user_id == user.id, Counterparty.accepted == True))
        return query.scalar() is not None

    async def user_has_counterparty(self, user: User) -> bool:
        query = await self.db.execute(
            select(Counterparty).where(Counterparty.user_id == user.id))
        return query.scalar() is not None

    async def create_friend_relation(
            self,
            user_id: uuid.UUID,
            friend_user_id: uuid.UUID,
    ) -> FriendRelation:
        return await self.create(FriendRelation(
            user_id=user_id,
            friend_user_id=friend_user_id
        ))

    async def get_friend_relation(
        self,
        user_id: uuid.UUID,
        friend_user_id: uuid.UUID
    ) -> FriendRelation:
        query = select(FriendRelation).where(
            or_(
                and_(FriendRelation.user_id == user_id,
                     FriendRelation.friend_user_id == friend_user_id),
                and_(FriendRelation.user_id == friend_user_id,
                     FriendRelation.friend_user_id == user_id)
            )
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def handle_friend_request(
        self,
        user_id: uuid.UUID,
        friend_user_id: uuid.UUID,
        status: bool
    ) -> FriendStatusResponse:
        relation = await self.get_friend_relation(user_id=user_id, friend_user_id=friend_user_id)

        if relation:
            sent_by_me = relation.user_id == user_id

            if relation.accepted:
                if not status:
                    await self.db.delete(relation)
                    await self.db.commit()
                    return FriendStatusResponse(
                        request_sent=False,
                        request_accepted=False,
                        request_sent_by_me=False
                    )
                return FriendStatusResponse(
                    request_sent=True,
                    request_accepted=True,
                    request_sent_by_me=sent_by_me
                )

            else:
                if not status:
                    await self.db.delete(relation)
                    await self.db.commit()
                    return FriendStatusResponse(
                        request_sent=False,
                        request_accepted=False,
                        request_sent_by_me=False
                    )
                if not sent_by_me:
                    relation.accepted = True
                    await self.db.commit()
                    return FriendStatusResponse(
                        request_sent=True,
                        request_accepted=True,
                        request_sent_by_me=False
                    )
                return FriendStatusResponse(
                    request_sent=True,
                    request_accepted=False,
                    request_sent_by_me=True
                )
        if not status:
            return FriendStatusResponse(
                request_sent=False,
                request_accepted=False,
                request_sent_by_me=False
            )

        new_relation = FriendRelation(
            user_id=user_id,
            friend_user_id=friend_user_id,
            accepted=False
        )
        self.db.add(new_relation)
        await self.db.commit()

        return FriendStatusResponse(
            request_sent=True,
            request_accepted=False,
            request_sent_by_me=True
        )

    async def users_is_friends(
        self,
        user_id: uuid.UUID,
        friend_user_id: uuid.UUID
    ) -> bool:
        query = select(FriendRelation).where(
            and_(
                FriendRelation.user_id == user_id,
                FriendRelation.friend_user_id == friend_user_id
            ) | and_(
                FriendRelation.user_id == friend_user_id,
                FriendRelation.friend_user_id == user_id
            ),
            FriendRelation.accepted == True
        )
        result = await self.db.execute(query)
        return result.scalars().first() is not None

    async def get_friends(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = settings.user_endpoints_users_count,
        query_string: str = None
    ) -> list[User]:
        end = page * page_size
        start = end - page_size
        query = select(User).join(
            FriendRelation,
            and_(or_(
                and_(FriendRelation.user_id == user_id,
                     FriendRelation.friend_user_id == User.id),
                and_(FriendRelation.friend_user_id == user_id,
                     FriendRelation.user_id == User.id)
            ), FriendRelation.accepted == True)
        ).where(User.id != user_id).options(
            selectinload(User.image)
        )

        if query_string:
            query = query.where(
                User.name.ilike(f"%{query_string}%")
            )
        query = query.order_by(
            FriendRelation.updated_at.desc()).slice(start, end)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_friends_invites(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = settings.user_endpoints_users_count,
        query_string: str = None,
        from_user: bool = False
    ) -> list[User]:
        end = page * page_size
        start = end - page_size

        # if from_user (use invites user sended) else use invites user received
        query = select(User).join(
            FriendRelation,
            and_(
                and_(FriendRelation.user_id == user_id,
                     FriendRelation.friend_user_id == User.id) if from_user else
                and_(FriendRelation.friend_user_id == user_id,
                     FriendRelation.user_id == User.id), FriendRelation.accepted == False)
        ).where(User.id != user_id).options(
            selectinload(User.image)
        )
        if query_string:
            query = query.where(
                User.name.ilike(f"%{query_string}%")
            )
        query = query.order_by(
            FriendRelation.updated_at.desc()).slice(start, end)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_moderators(self, search_string) -> list[User]:
        query = select(User).where(User.role == UserRole.MODERATOR)
        if search_string:
            query = query.where(User.name.ilike(f"%{search_string}%"))
        query = query.options(
            selectinload(User.image)
        ).order_by(User.created_at.desc())
        query = await self.db.execute(
            query
        )
        return query.scalars().all()

    async def get_user_by_vk_id(self, vk_user_id: int) -> User:
        query = await self.db.execute(
            select(User).join(VkOauthAccount, VkOauthAccount.user_id == User.id).where(
                VkOauthAccount.vk_user_id == vk_user_id
            )
        )
        return query.scalars().first()

    async def create_user(self, name: str, email: str, is_verified: bool, role: UserRole = UserRole.USER) -> User:
        user = await self.create(User(
            name=name,
            email=email,
            role=role,
            is_verified=is_verified,
        ))
        return user

    async def create_vk_account(self, user: User, vk_user_id: int) -> VkOauthAccount:
        vk_account = await self.create(VkOauthAccount(
            user_id=user.id,
            vk_user_id=vk_user_id
        ))
        return vk_account

    async def verify_mfa_code(self, user: User, code: int) -> bool:
        query = await self.db.execute(
            select(MFACode).where(
                MFACode.user_id == user.id,
                MFACode.code == code,
                MFACode.expires_at > func.now()
            )
        )
        mfa_code = query.scalars().first()
        if mfa_code:
            await self.db.delete(mfa_code)
            await self.db.commit()
            return True
        return False

    async def create_failed_login_attempt(self, user_id: uuid.UUID | None, ip: str, user_agent: str) -> FailedLoginAttempt:
        await self.create(FailedLoginAttempt(
            user_id=user_id,
            ip_address=ip,
            user_agent=user_agent
        ))

    async def get_failed_login_attempts_count(
        self,  ip: str, user_agent: str,  time_delta_minutes: int = 5
    ) -> int:
        time_threshold = datetime.now() - timedelta(minutes=time_delta_minutes)
        query = await self.db.execute(
            select(func.count(FailedLoginAttempt.id)).where(
                FailedLoginAttempt.ip_address == ip,
                FailedLoginAttempt.user_agent == user_agent,
                FailedLoginAttempt.created_at >= time_threshold,
                FailedLoginAttempt.active == True,
            )
        )
        return query.scalar()

    async def get_fingerprint_block(
        self, ip: str, user_agent: str
    ) -> FingerprintBlock:
        query = await self.db.execute(
            select(FingerprintBlock).where(
                FingerprintBlock.ip_address == ip,
                FingerprintBlock.user_agent == user_agent,
                FingerprintBlock.expiration_date >= datetime.now(),
                FingerprintBlock.active == True,
            )
        )
        return query.scalars().first()

    async def get_last_fingerprint_block(
        self, ip: str, user_agent: str
    ) -> FingerprintBlock:
        query = await self.db.execute(
            select(FingerprintBlock).where(
                FingerprintBlock.ip_address == ip,
                FingerprintBlock.user_agent == user_agent,
                FingerprintBlock.active == True,
            )
        )
        return query.scalars().first()

    async def get_last_login_block(
        self, user_id: uuid.UUID
    ) -> LoginBlock:
        query = await self.db.execute(
            select(LoginBlock).where(
                LoginBlock.user_id == user_id,
                LoginBlock.active == True,
            )
        )
        return query.scalars().first()

    async def get_login_block(
            self, user_id: uuid.UUID):
        query = await self.db.execute(
            select(LoginBlock).where(
                LoginBlock.user_id == user_id,
                LoginBlock.expiration_date >= datetime.now(),
                LoginBlock.active == True
            )
        )
        return query.scalars().first()

    async def add_to_blacklist(self, ip: str, user_agent: str, user_id: uuid.UUID) -> int:
        fingerprint_block = await self.get_last_fingerprint_block(
            ip=ip,
            user_agent=user_agent
        )
        login_block = await self.get_last_login_block(
            user_id=user_id
        )
        new_duration = 0
        if fingerprint_block or login_block:
            new_duration = (
                fingerprint_block or login_block).duration_minutes * settings.BAN_MINUTES_MULTIPLIER
            if fingerprint_block:
                new_minutes = fingerprint_block.duration_minutes * settings.BAN_MINUTES_MULTIPLIER
                fingerprint_block.duration_minutes = new_minutes
                fingerprint_block.expiration_date = datetime.now() + timedelta(minutes=new_minutes)
                await self.db.commit()
            else:
                new_fingerprint_block = LoginBlock(
                    user_id=user_id,
                    duration_minutes=new_duration,
                    expiration_date=datetime.now() + timedelta(minutes=new_duration)
                )
                await self.create(new_fingerprint_block)
            if login_block:
                login_block.duration_minutes = new_duration
                login_block.expiration_date = datetime.now() + timedelta(minutes=new_duration)
                await self.db.commit()
            else:
                new_block = LoginBlock(
                    user_id=user_id,
                    duration_minutes=new_duration,
                    expiration_date=datetime.now() + timedelta(minutes=new_duration)
                )
                await self.create(new_block)
        else:
            new_duration = settings.BAN_MINUTES
            new_fingerprint_block = FingerprintBlock(
                ip_address=ip,
                user_agent=user_agent,
                duration_minutes=settings.BAN_MINUTES,
                expiration_date=datetime.now() + timedelta(minutes=settings.BAN_MINUTES)
            )
            await self.create(new_fingerprint_block)
            if user_id:
                new_login_block = LoginBlock(
                    user_id=user_id,
                    duration_minutes=settings.BAN_MINUTES,
                    expiration_date=datetime.now() + timedelta(minutes=settings.BAN_MINUTES)
                )
                await self.create(new_login_block)
        await self.db.commit()
        return new_duration

    async def remove_fingerprint_block(self, ip: str, user_agent: str):
        await self.db.execute(
            update(FingerprintBlock).where(
                FingerprintBlock.ip_address == ip,
                FingerprintBlock.user_agent == user_agent,
            ).values(
                active=False
            )
        )
        await self.db.commit()

    async def remove_login_block(self, user_id: uuid.UUID):
        await self.db.execute(
            update(LoginBlock).where(
                LoginBlock.user_id == user_id
            ).values(
                active=False
            )
        )
        await self.db.commit()

    async def remove_failed_login_attempts(self, ip: str, user_agent: str):

        await self.db.execute(
            update(FailedLoginAttempt).where(
                FailedLoginAttempt.ip_address == ip,
                FailedLoginAttempt.user_agent == user_agent
            ).values(
                active=False
            )
        )
        await self.db.commit()
