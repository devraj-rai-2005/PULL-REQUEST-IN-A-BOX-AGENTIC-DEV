import json
from typing import Any, Dict, Set
from fastapi import WebSocket
import redis.asyncio as aioredis

from backend.config.settings import get_settings
from backend.core.logging import logger

settings = get_settings()


class EventBroadcaster:
    """Manages active WebSockets and bridges Redis Pub/Sub messages to clients."""

    def __init__(self):
        self._active_connections: Dict[str, Set[WebSocket]] = {}
        self._redis: aioredis.Redis | None = None

    async def get_redis(self) -> aioredis.Redis:
        if self._redis is None:
            self._redis = aioredis.from_url(
                settings.REDIS_URL, decode_responses=True
            )
        return self._redis

    async def connect(self, run_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        if run_id not in self._active_connections:
            self._active_connections[run_id] = set()
        self._active_connections[run_id].add(websocket)
        logger.info("Client connected to run stream", run_id=run_id)

    def disconnect(self, run_id: str, websocket: WebSocket) -> None:
        if run_id in self._active_connections:
            self._active_connections[run_id].discard(websocket)
            if not self._active_connections[run_id]:
                del self._active_connections[run_id]
        logger.info("Client disconnected from run stream", run_id=run_id)

    async def publish_event(
        self, run_id: str, event_type: str, data: Dict[str, Any]
    ) -> None:
        """Publishes an event packet to Redis and broadcasts to local WebSocket subscribers."""
        payload = {
            "run_id": run_id,
            "event_type": event_type,
            "data": data,
        }
        serialized = json.dumps(payload)

        # 1. Publish to Redis channel for multi-instance horizontal scaling
        r = await self.get_redis()
        await r.publish(f"run_events:{run_id}", serialized)

        # 2. Local broadcast to clients connected to this pod
        if run_id in self._active_connections:
            stale: Set[WebSocket] = set()
            for ws in self._active_connections[run_id]:
                try:
                    await ws.send_text(serialized)
                except Exception:
                    stale.add(ws)
            for dead_ws in stale:
                self.disconnect(run_id, dead_ws)


broadcaster = EventBroadcaster()