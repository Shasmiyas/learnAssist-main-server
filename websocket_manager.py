# websocket_manager.py
from fastapi import WebSocket
from typing import Dict, List
import json


class WebSocketManager:
    def __init__(self):
        self.active_connections: Dict[str, Dict[int, WebSocket]] = {}

    async def connect(self, session_id: str, user_id: int, websocket: WebSocket):
        await websocket.accept()

        if session_id not in self.active_connections:
            self.active_connections[session_id] = {}

        old_socket = self.active_connections[session_id].get(user_id)

        if old_socket:
            try:
                await old_socket.close()
            except:
                pass

        self.active_connections[session_id][user_id] = websocket

        print("Active connections:", self.active_connections)
        
    def disconnect(self, session_id: str, user_id: int):
        if session_id in self.active_connections:
            self.active_connections[session_id].pop(user_id, None)

            if not self.active_connections[session_id]:
                del self.active_connections[session_id]

    async def broadcast(self, session_id: str, message: str):
        """
        Send transcript text to all students in the session.
        """
        print("Broadcast called",session_id)
        if session_id not in self.active_connections:
            return

        disconnected = []

        for user_id, websocket in self.active_connections[session_id].items():
            try:
                await websocket.send_text(json.dumps(message))
            except Exception:
                disconnected.append(user_id)

        for user_id in disconnected:
            self.disconnect(session_id, user_id)
