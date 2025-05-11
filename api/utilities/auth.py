from fastapi import Depends, WebSocket, WebSocketException
from core.users_controller import get_jwt_strategy
from core.users_controller import get_jwt_strategy, get_user_manager


async def get_user_from_cookie(websocket: WebSocket, user_manager=Depends(get_user_manager)):
    cookie = websocket.cookies.get("fastapiusersauth")
    user = await get_jwt_strategy().read_token(cookie, user_manager)
    if not user:
        raise WebSocketException(
            code=401,
            reason="Invalid authentication credentials",
        )
    return user
