import uuid
from sqlalchemy import and_, delete, func, or_, select
from models.files_models import Image
from cruds.base_crud import BaseCRUD
from models.user_models import MFACode, User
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
