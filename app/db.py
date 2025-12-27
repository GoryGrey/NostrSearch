import aiosqlite
import json
import logging
import os
from typing import List, Optional
from .config import settings
from .models import IndexedEvent, SearchQueryInfo

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = settings.DB_PATH):
        self.db_path = db_path
        self._conn: Optional[aiosqlite.Connection] = None
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    async def get_conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            self._conn = await aiosqlite.connect(self.db_path)
            self._conn.row_factory = aiosqlite.Row
        return self._conn

    async def close(self):
        if self._conn:
            await self._conn.close()
            self._conn = None

    async def init_db(self):
        conn = await self.get_conn()
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                pubkey TEXT,
                created_at INTEGER,
                kind INTEGER,
                content TEXT,
                tags_json TEXT,
                relay TEXT
            )
        """)
        await conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS events_fts USING fts5(
                id UNINDEXED,
                content,
                pubkey,
                relay
            )
        """)
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_events_created_at ON events(created_at)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_events_kind ON events(kind)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_events_pubkey ON events(pubkey)")
        await conn.commit()

    async def store_event(self, event: IndexedEvent):
        try:
            conn = await self.get_conn()
            await conn.execute("""
                INSERT OR IGNORE INTO events (id, pubkey, created_at, kind, content, tags_json, relay)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                event.id,
                event.pubkey,
                event.created_at,
                event.kind,
                event.content,
                json.dumps(event.tags),
                event.relay
            ))
            
            if conn.total_changes > 0:
                await conn.execute("""
                    INSERT INTO events_fts (id, content, pubkey, relay)
                    VALUES (?, ?, ?, ?)
                """, (event.id, event.content, event.pubkey, event.relay))
                
            await conn.commit()
        except Exception as e:
            logger.error(f"Error storing event {event.id}: {e}")

    async def get_event_by_id(self, event_id: str) -> Optional[IndexedEvent]:
        conn = await self.get_conn()
        async with conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                return self._row_to_event(row)
        return None

    async def search_events(self, query_info: SearchQueryInfo) -> List[IndexedEvent]:
        query = """
            SELECT e.* FROM events e
            JOIN events_fts f ON e.id = f.id
            WHERE events_fts MATCH ?
        """
        params = [query_info.q]

        if query_info.since:
            query += " AND e.created_at >= ?"
            params.append(query_info.since)
        if query_info.until:
            query += " AND e.created_at <= ?"
            params.append(query_info.until)
        if query_info.authors:
            placeholders = ",".join(["?" for _ in query_info.authors])
            query += f" AND e.pubkey IN ({placeholders})"
            params.extend(query_info.authors)
        if query_info.kinds:
            placeholders = ",".join(["?" for _ in query_info.kinds])
            query += f" AND e.kind IN ({placeholders})"
            params.extend(query_info.kinds)

        query += " ORDER BY e.created_at DESC LIMIT ?"
        params.append(query_info.limit)

        conn = await self.get_conn()
        async with conn.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            return [self._row_to_event(row) for row in rows]

    async def get_count(self) -> int:
        conn = await self.get_conn()
        async with conn.execute("SELECT COUNT(*) FROM events") as cursor:
            row = await cursor.fetchone()
            return row[0]

    async def get_last_timestamp(self) -> Optional[int]:
        conn = await self.get_conn()
        async with conn.execute("SELECT MAX(created_at) FROM events") as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

    def _row_to_event(self, row) -> IndexedEvent:
        return IndexedEvent(
            id=row['id'],
            pubkey=row['pubkey'],
            created_at=row['created_at'],
            kind=row['kind'],
            content=row['content'],
            tags=json.loads(row['tags_json']),
            relay=row['relay']
        )

db = Database()
