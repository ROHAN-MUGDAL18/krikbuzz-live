
from collections import defaultdict
from fastapi import WebSocket
import asyncio


class ConnectionManager:
    def __init__(self):
        self.connections = defaultdict(set)
        self.lock = asyncio.Lock()

    async def connect(self, match_id: str, websocket: WebSocket):
        await websocket.accept()

        async with self.lock:
            self.connections[match_id].add(websocket)

    async def disconnect(self, match_id: str, websocket: WebSocket):
        async with self.lock:
            self.connections[match_id].discard(websocket)

            if not self.connections[match_id]:
                self.connections.pop(match_id, None)

    async def broadcast(self, match_id: str, event: dict):
        async with self.lock:
            clients = list(self.connections.get(match_id, set()))

        disconnected = []

        for client in clients:
            try:
                await client.send_json(event)
            except Exception:
                disconnected.append(client)

        for client in disconnected:
            await self.disconnect(match_id, client)


manager = ConnectionManager()
