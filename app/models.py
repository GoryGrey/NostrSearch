from pydantic import BaseModel, Field
from typing import List, Optional, Any

class NostrEvent(BaseModel):
    id: str
    pubkey: str
    created_at: int
    kind: int
    content: str
    tags: List[List[str]]
    sig: str

class IndexedEvent(BaseModel):
    id: str
    pubkey: str
    created_at: int
    kind: int
    content: str
    tags: List[List[str]]
    relay: str

class SearchQueryInfo(BaseModel):
    q: str
    since: Optional[int] = None
    until: Optional[int] = None
    authors: Optional[List[str]] = None
    kinds: Optional[List[int]] = None
    limit: int

class SearchResponse(BaseModel):
    results: List[IndexedEvent]
    total: int
    query_info: SearchQueryInfo

class HealthResponse(BaseModel):
    status: str
    connected_relays: List[str]
    event_count: int
    last_indexed_at: Optional[int]
