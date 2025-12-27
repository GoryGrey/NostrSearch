import os
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # API Settings
    PROJECT_NAME: str = "NostrSearch"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Nostr Settings
    NOSTR_RELAYS: List[str] = [
        "wss://relay.damus.io",
        "wss://nos.lol",
        "wss://relay.nostr.band"
    ]
    NOSTR_FILTER_TAGS: List[str] = []  # Empty means all
    # Security
    API_KEY: Optional[str] = None # None means disabled
    
    # Database Settings
    DB_PATH: str = "data/nostr_search.db"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__"
    )

settings = Settings()
