import logging
import asyncio
from .db import db
from .nostr_client import NostrClient
from .config import settings

logger = logging.getLogger(__name__)

class Indexer:
    def __init__(self):
        self.client = NostrClient(
            relays=settings.NOSTR_RELAYS,
            on_event=self.handle_event
        )
        self.total_indexed = 0

    async def handle_event(self, event):
        # The db.store_event handles deduplication via INSERT OR IGNORE
        await db.store_event(event)
        self.total_indexed += 1
        if self.total_indexed % 100 == 0:
            logger.info(f"Indexed {self.total_indexed} events so far.")

    async def start_indexing(self):
        logger.info("Starting Nostr indexing task...")
        await self.client.start()

# Global indexer instance
indexer = Indexer()
