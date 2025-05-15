from os import getenv
from passlib import pwd
from fastapi.logger import logger
from core.users_controller import create_user
from models.user_models import User, UserRole
from models.tags_models import Tag
from sqlalchemy import select
from db.session import async_session_maker
from core.config import settings


async def init_db():
    async with async_session_maker() as session:
        has_admin = await session.execute(select(
            User).where(User.role == UserRole.ADMIN))
        if not has_admin.scalar():
            password = pwd.genword(length=12, charset="ascii_72")
            email = settings.FIRST_SUPERUSER_EMAIL
            await create_user(email=email, password=password, name="Superuser", role=UserRole.ADMIN, is_verified=False)
            logger.warning(
                f"""\nSuperuser created successfully\nSuperuser email: {email}\nSuperuser password: {password}\n"""
            )
        await init_tags()


async def init_tags():
    tags = open('/root_directory/startup-tags.txt').read().splitlines()
    for tag in tags:
        tag = tag.strip()
        if tag:
            async with async_session_maker() as session:
                existing_tag = await session.execute(select(Tag).where(Tag.name == tag))
                if not existing_tag.scalar():
                    new_tag = Tag(name=tag)
                    session.add(new_tag)
                    await session.commit()
                    logger.warning(f"Tag '{tag}' added to the database.")
