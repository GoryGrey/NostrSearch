import logging
import asyncio
from fastapi import FastAPI, Query, HTTPException, Security, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from typing import Optional, List

from .config import settings
from .models import SearchResponse, SearchQueryInfo, HealthResponse, IndexedEvent
from .db import db
from .indexer import indexer
from .logger import setup_logging

# Setup structured logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

app = FastAPI(title=settings.PROJECT_NAME)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def verify_api_key(api_key: str = Security(api_key_header)):
    if settings.API_KEY and api_key != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Invalid or missing API Key")
    return api_key

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB
    await db.init_db()
    # Start the indexer as a background task
    task = asyncio.create_task(indexer.start_indexing())
    yield
    # Stop the indexer
    indexer.client.stop()
    try:
        await asyncio.wait_for(task, timeout=2.0)
    except (asyncio.CancelledError, asyncio.TimeoutError):
        pass
    # Close DB
    await db.close()

app.router.lifespan_context = lifespan

@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        connected_relays=settings.NOSTR_RELAYS,
        event_count=await db.get_count(),
        last_indexed_at=await db.get_last_timestamp()
    )

@app.get("/search", response_model=SearchResponse)
@limiter.limit("5/minute")
async def search(
    request: Request,
    q: str = Query(..., description="Search query string"),
    since: Optional[int] = Query(None),
    until: Optional[int] = Query(None),
    authors: Optional[str] = Query(None, description="Comma-separated pubkeys"),
    kinds: Optional[str] = Query(None, description="Comma-separated kinds"),
    limit: int = Query(50, ge=1, le=200),
    _ = Depends(verify_api_key)
):
    query_info = SearchQueryInfo(
        q=q,
        since=since,
        until=until,
        authors=authors.split(",") if authors else None,
        kinds=[int(k) for k in kinds.split(",")] if kinds else None,
        limit=limit
    )
    
    results = await db.search_events(query_info)
    return SearchResponse(
        results=results,
        total=len(results),
        query_info=query_info
    )

@app.get("/events/{event_id}", response_model=IndexedEvent)
async def get_event(event_id: str, _ = Depends(verify_api_key)):
    event = await db.get_event_by_id(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event
