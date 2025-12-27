import json
import asyncio
import logging
import websockets
import time
from typing import List, Optional, Callable
from .models import NostrEvent, IndexedEvent

logger = logging.getLogger(__name__)

class NostrClient:
    def __init__(self, relays: List[str], on_event: Callable[[IndexedEvent], None]):
        self.relays = relays
        self.on_event = on_event
        self._running = False
        self._tasks: List[asyncio.Task] = []

    async def connect_to_relay(self, relay_url: str):
        backoff = 1
        while self._running:
            try:
                async with websockets.connect(relay_url) as ws:
                    logger.info(f"Connected to {relay_url}")
                    
                    sub_id = f"sub_{int(time.time())}"
                    req = ["REQ", sub_id, {"kinds": [0, 1], "since": int(time.time()) - 86400, "limit": 100}]
                    await ws.send(json.dumps(req))
                    
                    backoff = 1
                    
                    while self._running:
                        try:
                            # Use timeout to periodically check self._running
                            message = await asyncio.wait_for(ws.recv(), timeout=1.0)
                            await self.handle_message(message, relay_url)
                        except asyncio.TimeoutError:
                            continue
                        except websockets.ConnectionClosed:
                            break
                        
            except Exception as e:
                if self._running:
                    logger.error(f"Error connecting to {relay_url}: {e}")
                    await asyncio.sleep(backoff)
                    backoff = min(backoff * 2, 60)
                else:
                    break

    async def handle_message(self, raw_message: str, relay_url: str):
        try:
            msg = json.loads(raw_message)
            if not isinstance(msg, list) or len(msg) < 2:
                return
            msg_type = msg[0]
            if msg_type == "EVENT" and len(msg) >= 3:
                event_data = msg[2]
                event = NostrEvent(**event_data)
                indexed_event = IndexedEvent(
                    id=event.id, pubkey=event.pubkey, created_at=event.created_at,
                    kind=event.kind, content=event.content, tags=event.tags, relay=relay_url
                )
                await self.on_event(indexed_event)
        except Exception as e:
            logger.debug(f"Failed to parse message from {relay_url}: {e}")

    async def start(self):
        self._running = True
        self._tasks = [asyncio.create_task(self.connect_to_relay(url)) for url in self.relays]
        try:
            await asyncio.gather(*self._tasks)
        except asyncio.CancelledError:
            logger.info("NostrClient tasks cancelled")

    def stop(self):
        self._running = False
        for task in self._tasks:
            task.cancel()
