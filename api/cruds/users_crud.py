import uuid
from sqlalchemy import and_, delete, or_, select
from models.files_models import Image
from cruds.base_crud import BaseCRUD
from models.user_models import User
from schemas.users import FriendStatusResponse, UserUpdate
from core.users_controller import get_user_manager_context
from models.user_models import UserRole, User, FriendRelation
from models.counterparty_models import Counterparty
from sqlalchemy.orm import selectinload
from models.events_models import Event
from core.config import settings


class UsersCRUD(BaseCRUD):
    async def get_user_by_id(self, user_id: uuid.UUID) -> User:
        query = await self.db.execute(select(User).where(User.id == user_id).options(
            selectinload(User.image)
        ))
        return query.scalars().first()

    async def search_users(self, query_string: str = None, page: int = 1, page_size: int = settings.user_endpoints_users_count) -> list[User]:
        end = page * page_size
        start = end - page_size
        query = select(User)
        if query_string:
            query = query.where(User.name.ilike(f"%{query_string}%"))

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

    async def update_user(self, user: User, user_data: UserUpdate, update_as_moderator: bool = False) -> User:
        if update_as_moderator:
            user.role = user_data.role
        user.name = user_data.name
        user.email = user_data.email
        user.events_private = user_data.events_private
        if user_data.password:
            async with get_user_manager_context(self.db) as user_manager:
                user.hashed_password = user_manager.password_helper.hash(
                    user_data.password)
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
        # Get any existing friend relation between the users
        relation = await self.get_friend_relation(user_id=user_id, friend_user_id=friend_user_id)

        # Determine if this is sent by current user or received from friend
        if relation:
            sent_by_me = relation.user_id == user_id
            print(
                f"Existing relation found: {relation}, sent by me: {sent_by_me}")

            # Case 1: The relation is already accepted
            if relation.accepted:
                # If status is False, we want to remove the friendship
                if not status:
                    print(f"Deleting accepted relation: {relation}")
                    await self.db.delete(relation)
                    await self.db.commit()
                    return FriendStatusResponse(
                        request_sent=False,
                        request_accepted=False,
                        request_sent_by_me=False
                    )
                # Otherwise keep the existing accepted friendship
                return FriendStatusResponse(
                    request_sent=True,
                    request_accepted=True,
                    request_sent_by_me=sent_by_me
                )

            # Case 2: It's a pending request
            else:
                # If we don't want the friendship
                if not status:
                    print(f"Deleting pending relation: {relation}")
                    await self.db.delete(relation)
                    await self.db.commit()
                    return FriendStatusResponse(
                        request_sent=False,
                        request_accepted=False,
                        request_sent_by_me=False
                    )

                # If we want to accept a request that was sent to us
                if not sent_by_me:
                    print(f"Accepting relation from friend: {relation}")
                    relation.accepted = True
                    await self.db.commit()
                    return FriendStatusResponse(
                        request_sent=True,
                        request_accepted=True,
                        request_sent_by_me=False
                    )

                # If it's our own pending request and we still want it
                return FriendStatusResponse(
                    request_sent=True,
                    request_accepted=False,
                    request_sent_by_me=True
                )

        # No relation exists
        if not status:
            print("No relation and status is False")
            return FriendStatusResponse(
                request_sent=False,
                request_accepted=False,
                request_sent_by_me=False
            )

        # Create a new friend request
        print("Creating new friend request")
        new_relation = FriendRelation(
            user_id=user_id,
            friend_user_id=friend_user_id,
            accepted=False
        )
        self.db.add(new_relation)
        await self.db.commit()
        print(f"New friend relation created: {new_relation}")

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

    async def get_moderators(self) -> list[User]:
        query = await self.db.execute(
            select(User).where(User.role == UserRole.MODERATOR).options(
                selectinload(User.image)
            ).order_by(User.created_at.desc())
        )
        return query.scalars().all()
