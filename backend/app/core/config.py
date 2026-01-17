"""
Application Configuration

Centralized configuration management using environment variables with sensible defaults.
"""

import os
from dataclasses import dataclass
from typing import List
from functools import lru_cache


@dataclass
class Settings:
    """Application settings loaded from environment variables."""
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # CORS
    CORS_ORIGINS: List[str] = None
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100  # requests per window
    RATE_LIMIT_WINDOW: int = 60  # seconds
    
    # Security
    MAX_CODE_LENGTH: int = 50000  # max characters in code input
    MAX_RESULTS: int = 100  # max function calls to verify
    
    # Database
    CHROMA_DB_PATH: str = None
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    def __post_init__(self):
        if self.CORS_ORIGINS is None:
            # Default: allow all in dev, restrict in production
            self.CORS_ORIGINS = ["*"] if self.DEBUG else ["http://localhost:8000"]
        
        if self.CHROMA_DB_PATH is None:
            from pathlib import Path
            self.CHROMA_DB_PATH = str(Path(__file__).parent.parent / "data" / "chroma_db")


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached application settings.
    
    Loads from environment variables with sensible defaults.
    """
    return Settings(
        HOST=os.getenv("HOST", "0.0.0.0"),
        PORT=int(os.getenv("PORT", "8000")),
        DEBUG=os.getenv("DEBUG", "false").lower() == "true",
        CORS_ORIGINS=os.getenv("CORS_ORIGINS", "*").split(","),
        RATE_LIMIT_REQUESTS=int(os.getenv("RATE_LIMIT_REQUESTS", "100")),
        RATE_LIMIT_WINDOW=int(os.getenv("RATE_LIMIT_WINDOW", "60")),
        MAX_CODE_LENGTH=int(os.getenv("MAX_CODE_LENGTH", "50000")),
        MAX_RESULTS=int(os.getenv("MAX_RESULTS", "100")),
        CHROMA_DB_PATH=os.getenv("CHROMA_DB_PATH"),
        LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
    )
