"""Configuration module with validated environment settings."""

import os
from functools import lru_cache
from typing import Literal


@lru_cache
def get_settings() -> "Settings":
    """Get cached settings instance."""
    return Settings()


class Settings:
    """Application settings with validation."""
    
    def __init__(self) -> None:
        # Environment
        self.environment: Literal["development", "staging", "production"] = (
            os.getenv("ENVIRONMENT", "development")
        )
        
        # Database
        self.database_url: str = os.getenv(
            "DATABASE_URL", 
            "postgresql://app:app@localhost:5432/app_db"
        )
        
        # Redis
        self.redis_url: str = os.getenv(
            "REDIS_URL", 
            "redis://localhost:6379/0"
        )
        
        # Application settings
        self.secret_key: str = os.getenv(
            "SECRET_KEY", 
            "change-this-to-a-secret-key"
        )
        
        # Embedding
        self.embedding_provider: str = os.getenv(
            "EMBEDDING_PROVIDER", 
            "hf"
        )
        
        self.embedding_model: str = os.getenv(
            "EMBEDDING_MODEL", 
            "all-MiniLM-L6-v2"
        )

        self.embedding_dimensions: int = int(
            os.getenv("EMBEDDING_DIMENSIONS", "384")
        )

        # Exported uppercase attributes for test compatibility
        self.EMBEDDING_MODEL = self.embedding_model

        # Exported uppercase attribute for test compatibility
        self.EMBEDDING_DIMENSION = self.embedding_dimensions
        
        # Reranker
        self.reranker_provider: str = os.getenv(
            "RERANKER_PROVIDER", 
            "default"
        )
        
        # Routing settings
        self.top_k: int = int(os.getenv("TOP_K", "10"))
        self.score_threshold: float = float(
            os.getenv("SCORE_THRESHOLD", "0.75")
        )
        self.max_recipients: int = int(
            os.getenv("MAX_RECIPIENTS", "5")
        )
        
        if self.reranker_provider not in {"default", "hybrid-v1", "hybrid-v2"}:
            raise ValueError("RERANKER_PROVIDER must be default, hybrid-v1 or hybrid-v2")
        if not 0 <= self.score_threshold <= 1 or min(self.top_k, self.max_recipients) < 1:
            raise ValueError("Invalid routing threshold or limits")

        # Webhook settings
        self.webhook_timeout: int = int(
            os.getenv("WEBHOOK_TIMEOUT", "30")
        )
        self.webhook_retries: int = int(
            os.getenv("WEBHOOK_RETRIES", "3")
        )
        self.webhook_secret_rotation: bool = (
            os.getenv("WEBHOOK_SECRET_ROTATION", "false")
            == "true"
        )
        
        # Log level
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    def validate(self) -> bool:
        """Validate that required settings are present."""
        errors = []
        
        if self.environment not in ("development", "staging", "production"):
            errors.append("INVALID_ENVIRONMENT")
        
        if not self.secret_key or self.secret_key == "change-this-to-a-secret-key":
            errors.append("MISSING_SECRET_KEY")
        
        if errors:
            raise ValueError(f"Configuration errors: {errors}")
        
        return True


# Global settings instance (as would be expected by early commits)
settings = Settings()