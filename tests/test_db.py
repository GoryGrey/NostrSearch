import pytest
import os
import json
import asyncio
from app.db import Database
from app.models import IndexedEvent, SearchQueryInfo

@pytest.fixture
async def temp_db(tmp_path):
    db_file = tmp_path / "test.db"
    db_instance = Database(str(db_file))
    await db_instance.init_db()
    yield db_instance
    await db_instance.close()

@pytest.mark.asyncio
async def test_store_and_get_event(temp_db):
    event = IndexedEvent(
        id="test_id",
        pubkey="test_pubkey",
        created_at=1000,
        kind=1,
        content="Hello Nostr!",
        tags=[["t", "nostr"]],
        relay="wss://test.relay"
    )
    await temp_db.store_event(event)
    
    retrieved = await temp_db.get_event_by_id("test_id")
    assert retrieved is not None
    assert retrieved.content == "Hello Nostr!"
    assert retrieved.id == "test_id"

@pytest.mark.asyncio
async def test_deduplication(temp_db):
    event = IndexedEvent(
        id="dup_id",
        pubkey="pubkey",
        created_at=1000,
        kind=1,
        content="Content",
        tags=[],
        relay="relay1"
    )
    await temp_db.store_event(event)
    await temp_db.store_event(event) # Duplicate
    
    assert await temp_db.get_count() == 1

@pytest.mark.asyncio
async def test_search(temp_db):
    events = [
        IndexedEvent(id="1", pubkey="p1", created_at=100, kind=1, content="bitcoin is cool", tags=[], relay="r1"),
        IndexedEvent(id="2", pubkey="p2", created_at=200, kind=1, content="nostr is better", tags=[], relay="r1"),
        IndexedEvent(id="3", pubkey="p1", created_at=300, kind=0, content="about me", tags=[], relay="r1"),
    ]
    for e in events:
        await temp_db.store_event(e)
        
    # Search by content
    results = await temp_db.search_events(SearchQueryInfo(q="bitcoin", limit=10))
    assert len(results) == 1
    assert results[0].id == "1"
    
    # Search by author
    results = await temp_db.search_events(SearchQueryInfo(q="nostr", authors=["p2"], limit=10))
    assert len(results) == 1
    
    # Search by kind
    results = await temp_db.search_events(SearchQueryInfo(q="about", kinds=[0], limit=10))
    assert len(results) == 1
    assert results[0].kind == 0
