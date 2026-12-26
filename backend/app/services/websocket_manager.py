
from collections import defaultdict
import asyncio
import time

from fastapi import WebSocket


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

    async def _send(self, client: WebSocket, event: dict):
        try:
            await asyncio.wait_for(
                client.send_json(event),
                timeout=1.0
            )
            return client, True
        except Exception:
            return client, False

    async def broadcast(self, match_id: str, event: dict):
        async with self.lock:
            clients = list(self.connections.get(match_id, set()))

        if not clients:
            return

        started = time.perf_counter()

        results = await asyncio.gather(
            *(self._send(client, event) for client in clients)
        )

        elapsed_ms = (time.perf_counter() - started) * 1000

        successful = 0

        for client, success in results:
            if success:
                successful += 1
            else:
                await self.disconnect(match_id, client)

        print(
            f"WS BROADCAST | clients={len(clients)} "
            f"| successful={successful} "
            f"| duration={elapsed_ms:.2f} ms"
        )


manager = ConnectionManager()
