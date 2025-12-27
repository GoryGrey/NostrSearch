# Architecture & Design 🏗️

NostrSearch is designed to be a high-performance, lightweight indexing and search service for the Nostr protocol.

## System Overview

```mermaid
graph TD
    subgraph "Nostr Network"
        R1["Relay 1"]
        R2["Relay 2"]
        R3["Relay 3"]
    end

    Indexer["Nostr Indexer (app/indexer.py)"]
    Client["Nostr Client (app/nostr_client.py)"]
    DB["SQLite + FTS5 (app/db.py)"]
    API["FastAPI API (app/main.py)"]

    R1 -.-> Client
    R2 -.-> Client
    R3 -.-> Client
    
    Client --> Indexer
    Indexer --> DB
    API --> DB
    User["User/Client"] --> API
```

## Components

### 1. Nostr Client (`app/nostr_client.py`)
- Manages asynchronous WebSocket connections to multiple relays.
- Implements NIP-01 message handling.
- Uses exponential backoff for reconnections.
- Handles clean shutdown via task cancellation.

### 2. Indexer (`app/indexer.py`)
- Receives events from the client via an async callback.
- Deduplicates events using SQLite's `INSERT OR IGNORE`.
- Filters events based on kind (defaulting to 0 and 1).

### 3. Database (`app/db.py`)
- Uses `aiosqlite` for non-blocking I/O.
- Implements **SQLite FTS5** for full-text searching across event content.
- External content indexing is simulated for performance, ensuring search queries result in high-performance range scans rather than full table scans.
- Maintains indexes on `created_at`, `kind`, and `pubkey`.

### 4. API Layer (`app/main.py`)
- Built with FastAPI for high-performance asynchronous request handling.
- Implements the **Lifespan API** for robust service startup and shutdown.
- Includes `SlowAPI` for rate limiting and `CORSMiddleware` for cross-origin security.

## Data Persistence
By default, the SQLite database is stored in the `data/` directory. When running via Docker, this directory is mounted as a volume to ensure persistent storage across container restarts.
