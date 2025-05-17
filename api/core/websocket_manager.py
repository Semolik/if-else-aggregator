
import uuid
from fastapi import Request, WebSocket


class WebsocketManager:
    def __init__(self):
        self.active_connections = []

    def add_connection(self, websocket: WebSocket, user_id: uuid.UUID):
        self.active_connections.append({
            "websocket": websocket,
            "user_id": user_id
        })

    def remove_connection(self, websocket: WebSocket):
        self.active_connections = [
            conn for conn in self.active_connections if conn["websocket"] != websocket]

    async def send_message(self, user_id: uuid.UUID, message: str | dict):
        for conn in self.active_connections:
            if conn["user_id"] == user_id:
                if isinstance(message, str):
                    await conn["websocket"].send_text(str(message))
                else:
                    await conn["websocket"].send_json(message)


websocket_manager_instance = WebsocketManager()
