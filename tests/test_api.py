import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import db
from app.models import IndexedEvent
from app.config import settings

client = TestClient(app)

@pytest.fixture(autouse=True)
async def setup_db():
    await db.init_db()
    yield
    await db.close()

@pytest.mark.asyncio
async def test_health():
    # Use the app's lifepsan indirectly or just test the endpoint
    # TestClient doesn't trigger lifespan by default unless used with context
    with TestClient(app) as local_client:
        response = local_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"

@pytest.mark.asyncio
async def test_search_api_no_key():
    settings.API_KEY = "test_key"
    with TestClient(app) as local_client:
        response = local_client.get("/search?q=test")
        assert response.status_code == 403
        
        response = local_client.get("/search?q=test", headers={"X-API-Key": "test_key"})
        assert response.status_code == 200
    settings.API_KEY = None

@pytest.mark.asyncio
async def test_search_api_success():
    settings.API_KEY = None
    # Seed an event
    event = IndexedEvent(
        id="api_test_id",
        pubkey="api_pubkey",
        created_at=1500,
        kind=1,
        content="API test content",
        tags=[],
        relay="relay_api"
    )
    await db.store_event(event)
    
    with TestClient(app) as local_client:
        response = local_client.get("/search?q=test")
        assert response.status_code == 200
        data = response.json()
        assert len(data["results"]) >= 1

@pytest.mark.asyncio
async def test_rate_limiting():
    settings.API_KEY = None
    with TestClient(app) as local_client:
        # Hit search multiple times
        for _ in range(6):
            response = local_client.get("/search?q=test")
        
        assert response.status_code == 429
