from __future__ import annotations

import json
from collections import defaultdict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

websocket_router = APIRouter()


class ConnectionManager:
    def __init__(self) -> None:
        self.rooms: dict[str, list[WebSocket]] = defaultdict(list)

    async def connect(self, room: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms[room].append(websocket)

    def disconnect(self, room: str, websocket: WebSocket) -> None:
        if websocket in self.rooms[room]:
            self.rooms[room].remove(websocket)

    async def broadcast(self, room: str, sender: WebSocket, message: dict) -> None:
        for connection in self.rooms[room]:
            if connection is not sender:
                await connection.send_text(json.dumps(message))


manager = ConnectionManager()


@websocket_router.websocket("/ws/signaling/{room_id}")
async def webrtc_signaling(websocket: WebSocket, room_id: str) -> None:
    await manager.connect(room_id, websocket)
    try:
        while True:
            payload = json.loads(await websocket.receive_text())
            if payload.get("type") in {"offer", "answer", "ice-candidate", "avatar-event", "chat-event"}:
                await manager.broadcast(room_id, websocket, payload)
    except WebSocketDisconnect:
        manager.disconnect(room_id, websocket)
