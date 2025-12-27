# Development Guide 🛠️

So you want to hack on NostrSearch? Great! Here is what you need to know.

## Local Development Setup

1. **Virtual Environment**:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   ```

2. **Install Dev Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Running in Reload Mode**:
   ```bash
   uvicorn app.main:app --reload
   ```

## Project Structure

```text
├── app/
│   ├── config.py      # Configuration management
│   ├── db.py          # Database layer (SQLite+FTS5)
│   ├── indexer.py     # Ingestion logic
│   ├── logger.py      # Structured JSON logging
│   ├── main.py        # FastAPI routes & lifespan
│   ├── models.py      # Pydantic models
│   └── nostr_client.py# WebSocket client
├── data/              # Database storage (gitignored)
├── docs/              # Detailed documentation
├── tests/             # Comprehensive test suite
├── Dockerfile         # Production container config
└── requirements.txt   # Project dependencies
```

## Running Tests

We use `pytest` for all testing.

```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest tests/test_db.py
```

### Manual Integration Test
To see real data flowing through the system:
```bash
python -m tests.manual_test_live
```

## Coding Standards
- **Async First**: Use `await` for all I/O operations (DB, Network).
- **Type Safety**: Use Pydantic models for all data definitions.
- **Logging**: Use the logger defined in `app/logger.py` to ensure JSON format.
