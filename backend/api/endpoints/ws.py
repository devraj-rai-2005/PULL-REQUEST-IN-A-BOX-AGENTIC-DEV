import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import redis.asyncio as aioredis

from backend.config.settings import get_settings
from backend.core.events import broadcaster
from backend.core.logging import logger

settings = get_settings()
ws_router = APIRouter(tags=["WebSockets"])


@ws_router.websocket("/ws/runs/{run_id}")
async def run_websocket_endpoint(websocket: WebSocket, run_id: str):
    """Subscribes client to live agent discussion, tool calls, and container logs."""
    await broadcaster.connect(run_id, websocket)

    # Connect to Redis to listen for events published by the Arq worker process
    r = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    pubsub = r.pubsub()
    channel_name = f"run_events:{run_id}"
    await pubsub.subscribe(channel_name)

    async def forward_redis_to_websocket():
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    await websocket.send_text(message["data"])
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.warning("WebSocket forward error", run_id=run_id, error=str(e))

    # Run Redis listener in background
    forward_task = asyncio.create_task(forward_redis_to_websocket())

    try:
        while True:
            await websocket.receive_text()
    except (WebSocketDisconnect, Exception) as e:
        logger.info("WebSocket client disconnected", run_id=run_id)
    finally:
        forward_task.cancel()
        await pubsub.unsubscribe(channel_name)
        await pubsub.close()
        await r.aclose()
        broadcaster.disconnect(run_id, websocket)