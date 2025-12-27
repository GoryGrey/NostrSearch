# API Documentation 📚

NostrSearch provides a simple but powerful REST API to search for indexed Nostr events.

## Endpoints

### 1. Health Check
`GET /health`

Returns the current status of the service, connected relays, and indexing statistics.

**Response Example:**
```json
{
  "status": "ok",
  "connected_relays": ["wss://relay.damus.io", "wss://nos.lol"],
  "event_count": 1542,
  "last_indexed_at": 1703632000
}
```

### 2. Search
`GET /search`

Searches the indexed events using full-text search and various filters.

**Query Parameters:**
| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `q` | string | **Yes** | The search query string (FTS5). |
| `since` | integer | No | Unix timestamp for the start of the search range. |
| `until` | integer | No | Unix timestamp for the end of the search range. |
| `authors` | string | No | Comma-separated list of public keys. |
| `kinds` | string | No | Comma-separated list of event kinds (e.g., `0,1`). |
| `limit` | integer | No | Limit the number of results (default: 50, max: 200). |

**Headers:**
- `X-API-Key`: Required if `API_KEY` is configured in the environment.

**Response Example:**
```json
{
  "results": [
    {
      "id": "...",
      "pubkey": "...",
      "created_at": 1703631000,
      "kind": 1,
      "content": "Hello #Nostr!",
      "tags": [["t", "nostr"]],
      "relay": "wss://nos.lol"
    }
  ],
  "total": 1,
  "query_info": {
    "q": "Hello",
    "limit": 50
  }
}
```

### 3. Get Event
`GET /events/{event_id}`

Retrieves a single event by its unique ID.

**Response Example:**
```json
{
  "id": "...",
  "pubkey": "...",
  "created_at": 1703631000,
  "kind": 1,
  "content": "Hello #Nostr!",
  "tags": [["t", "nostr"]],
  "relay": "wss://nos.lol"
}
```

## Error Handling
- `403 Forbidden`: Missing or invalid `X-API-Key`.
- `404 Not Found`: Event with the specified ID does not exist.
- `429 Too Many Requests`: Rate limit exceeded (5 requests per minute by default).
