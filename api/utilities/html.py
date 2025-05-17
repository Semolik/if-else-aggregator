import uuid
from models.user_models import User
from core.config import settings


def get_html_link(href: str, text: str) -> str:

    return f'<a href="{href}">{text}</a>'


def get_user_link(user: User) -> str:
    return get_html_link(
        href=f"{settings.HOST}/users/{user.id}",
        text=user.name,
    )
