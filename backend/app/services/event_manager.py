import asyncio
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class EventManager:
    def __init__(self):
        self.subscribers: List[asyncio.Queue] = []
        self.lock = asyncio.Lock()

    async def subscribe(self) -> asyncio.Queue:
        queue = asyncio.Queue(maxsize=100)
        async with self.lock:
            self.subscribers.append(queue)
        return queue

    async def unsubscribe(self, queue: asyncio.Queue):
        async with self.lock:
            if queue in self.subscribers:
                self.subscribers.remove(queue)

    async def publish(self, event: Dict[str, Any]):
        async with self.lock:
            for queue in self.subscribers:
                try:
                    queue.put_nowait(event)
                except asyncio.QueueFull:
                    logger.warning("A websocket subscriber queue is full. Dropping event.")
                except Exception as e:
                    logger.error(f"Error publishing to queue: {e}")

event_manager = EventManager()
