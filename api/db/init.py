from os import getenv
from passlib import pwd
from fastapi.logger import logger
from core.users_controller import create_user
from models.user_models import User, UserRole
from sqlalchemy import select
from db.session import async_session_maker


async def init_db():
    async with async_session_maker() as session:
        has_admin = await session.execute(select(
            User).where(User.role == UserRole.ADMIN))
        if not has_admin.scalar():
            password = pwd.genword(length=12, charset="ascii_72")
            email = getenv("FIRST_SUPERUSER_EMAIL")
            await create_user(email=email, password=password, name="Superuser", role=UserRole.ADMIN)
            logger.warning(
                f"""\nSuperuser created successfully\nSuperuser email: {email}\nSuperuser password: {password}\n"""
            )
