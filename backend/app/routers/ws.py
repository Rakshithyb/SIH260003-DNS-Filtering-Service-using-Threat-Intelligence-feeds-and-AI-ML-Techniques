from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging
from app.services.event_manager import event_manager

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    queue = await event_manager.subscribe()
    try:
        while True:
            # Wait for events from the queue
            event = await queue.get()
            await websocket.send_json(event)
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await event_manager.unsubscribe(queue)
