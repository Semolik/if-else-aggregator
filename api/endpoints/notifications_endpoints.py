
from typing import List
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from utilities.auth import get_user_from_cookie
from core.websocket_manager import websocket_manager_instance
from cruds.notifications_crud import NotificationsCRUD
from schemas.notifications import NotificationRead
from core.users_controller import current_user
from models.user_models import User
from db.session import get_async_session


api_router = APIRouter(prefix="/notifications", tags=["notifications"])


@api_router.get("/", response_model=List[NotificationRead])
async def get_notifications(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    notifications_crud = NotificationsCRUD(db)
    return await notifications_crud.get_notifications(user_id=current_user.id)


@api_router.websocket("/ws")
async def websocket_notifications(
    websocket: WebSocket,
    current_user=Depends(get_user_from_cookie)
):
    await websocket.accept()
    print(f"WebSocket connection established for user: {current_user.id}")
    websocket_manager_instance.add_connection(websocket, current_user.id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager_instance.remove_connection(websocket)


@api_router.post("/send")
async def send_notification(
    text: str,
    current_user: User = Depends(current_user),
    db=Depends(get_async_session),
):
    notifications_crud = NotificationsCRUD(db)
    await notifications_crud.create_notification(
        user_id=current_user.id,
        text=text
    )


@api_router.get("/unread-count", response_model=int)
async def get_unread_notifications_count(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user),
):
    notifications_crud = NotificationsCRUD(db)
    return await notifications_crud.get_unread_notifications_count(user_id=current_user.id)


@api_router.post("/read-all", status_code=204)
async def read_all_notifications(
    db=Depends(get_async_session),
    current_user: User = Depends(current_user)
):
    notifications_crud = NotificationsCRUD(db)
    await notifications_crud.read_all_notifications(
        user_id=current_user.id
    )
