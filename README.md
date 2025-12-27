# NostrSearch

A production-grade Nostr indexing and search service. It crawls Nostr relays, indexes events (notes and profiles) into SQLite with FTS5 using asynchronous I/O, and exposes a hardened search API.

## Features

- **Relay Indexing**: Connects to multiple relays and subscribes to kind 0 (profiles) and kind 1 (notes).
- **Asynchronous I/O**: High-concurrency database access via `aiosqlite`.
- **Full-Text Search**: Powered by SQLite FTS5 for fast content reaching.
- **Production Hardened**:
  - **Rate Limiting**: Protects endpoints from abuse (default 5 req/min).
  - **Security**: Optional API Key authentication.
  - **Observability**: Structured JSON logging for monitoring and debugging.
- **Easy Setup**: Run locally via Python virtual environment or anywhere via Docker.

## Documentation 📚

- [API Reference](docs/API.md) - Detailed endpoint and response definitions.
- [Architecture](docs/ARCHITECTURE.md) - Design overview and component breakdown.
- [Development Guide](docs/DEVELOPMENT.md) - Setup, testing, and contribution tips.

## Architecture

```mermaid
graph LR
    Relay1["Nostr Relay"] --> Indexer
    Relay2["Nostr Relay"] --> Indexer
    Indexer --> DB["SQLite + FTS5"]
    DB --> API["FastAPI"]
    API --> Search["/search"]
    API --> Health["/health"]
```

## Local Setup (No Docker)

1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the service**:
   Create a `.env` file or modify `app/config.py`.
   - `NOSTR_RELAYS`: Comma-separated list of relay URLs.
   - `API_KEY`: Set an API key to enable authentication (optional).
   - `DB_PATH`: Path to the SQLite database.

4. **Run the service**:
   ```bash
   uvicorn app.main:app --reload
   ```

## Running with Docker

```bash
docker-compose up --build
```

## API Usage

### Endpoints

- **Health Check**: `GET /health`
- **Search**: `GET /search?q=nostr&kinds=1&limit=50`
  - Headers: `X-API-Key: <your_key>` (if enabled)
  - Query Params:
    - `q`: Search query string.
    - `since/until`: Unix timestamps.
    - `authors`: Comma-separated pubkeys.
    - `kinds`: Comma-separated kinds (0, 1).
- **Get Event**: `GET /events/{id}`

### Rate Limits
The `/search` endpoint is rate-limited to 5 requests per minute by default to prevent abuse.

## Testing

Run automated tests:
```bash
python -m pytest
```

Run a live relay test:
```bash
python -m tests.manual_test_live
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
**Tags:** `nostr` `indexer` `search-engine` `fastapi` `sqlite` `fts5` `asyncio` `production-grade` `websockets` `python`
