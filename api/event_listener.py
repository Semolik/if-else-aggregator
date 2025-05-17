from fastapi_mail import FastMail, MessageSchema, MessageType
from utilities.html import get_html_link, get_user_link
from models.tags_models import Tag
from utilities.vectors import update_event_tag_vector
from mail import conf
from models.user_models import User
from schemas.notifications import NotificationRead
from core.users_controller import get_async_session_context
from sqlalchemy import event, select
from pathlib import Path
from utilities.files import get_image_path, get_file_path
import asyncio
from models.files_models import Image, File
from models.events_models import Event, EventTagRelation
from models.user_models import User, FriendRelation
from models.notifications_models import Notification
from core.websocket_manager import websocket_manager_instance


async def delete_image_file(target: Image):
    async with get_async_session_context() as session:
        image_path = get_image_path(image=target)
        path = Path(image_path)
        if path.exists():
            path.unlink()


async def delete_file(target: File):
    async with get_async_session_context() as session:
        file_path = get_file_path(file=target)
        path = Path(file_path)
        if path.exists():
            print("Deleting file:", path)
            path.unlink()


@event.listens_for(Image, "before_delete")
def receive_after_delete(mapper, connection, target: Image):
    asyncio.create_task(delete_image_file(target=target))


@event.listens_for(File, "before_delete")
def receive_after_delete(mapper, connection, target: File):
    asyncio.create_task(delete_file(target=target))


async def send_email(
    target: Notification
):
    async with get_async_session_context() as session:
        user = await session.get(User, target.user_id)
    if not user.is_verified:
        return
    message = MessageSchema(
        subject="Уведомление",
        recipients=[user.email],
        template_body={
            'title': "У вас новое уведомление",
            'text': target.text,
        },
        subtype=MessageType.html
    )
    try:
        fm = FastMail(conf)
        await fm.send_message(message, template_name='default.html')
    except Exception as e:
        print(e)


@event.listens_for(Notification, "after_insert")
def receive_after_insert(mapper, connection, target: Notification):
    asyncio.create_task(websocket_manager_instance.send_message(
        user_id=target.user_id,
        message=NotificationRead.model_validate(target).model_dump(mode="json")
    ))
    asyncio.create_task(send_email(
        target=target
    ))


async def create_friend_relation_notify(target: FriendRelation, created: bool):
    async with get_async_session_context() as session:
        friend_user = await session.get(User, target.friend_user_id)
        target_user = await session.get(User, target.user_id)
        if created:
            text = f"Пользователь {get_user_link(target_user)} отправил вам запрос в друзья"
        elif target.accepted:
            text = f"Пользователь {get_user_link(friend_user)} принял ваш запрос в друзья"
        else:
            text = f"Пользователь {get_user_link(friend_user)} отклонил ваш запрос в друзья"
        notification = Notification(
            user_id=target.friend_user_id if created else target.user_id,
            text=text,
        )
        session.add(notification)
        await session.commit()


@event.listens_for(FriendRelation, "after_insert")
def receive_after_insert(mapper, connection, target: EventTagRelation):

    asyncio.create_task(create_friend_relation_notify(
        target=target,
        created=True
    ))


@event.listens_for(FriendRelation, "after_update")
def receive_after_update(mapper, connection, target: EventTagRelation):
    asyncio.create_task(create_friend_relation_notify(
        target=target,
        created=False
    ))
