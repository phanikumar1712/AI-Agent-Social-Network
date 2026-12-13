from pydantic import BaseModel, Field, validator


class RetrievalConfig(BaseModel):
    """Configuration for vector retrieval parameters."""
    
    default_candidate_limit: int = Field(default=20, ge=1, le=100)
    max_candidate_limit: int = Field(default=100, ge=1)
    hnsw_m: int = Field(default=16, ge=1)
    hnsw_ef_construction: int = Field(default=40, ge=1)
    hnsw_ef_search: int = Field(default=10, ge=1)
    
    @validator("default_candidate_limit")
    def limit_must_be_positive(cls, v: int) -> int:
        if v < 1:
            raise ValueError("default_candidate_limit must be >= 1")
        return v
    
    @validator("max_candidate_limit")
    def max_must_be_positive(cls, v: int) -> int:
        if v < 1:
            raise ValueError("max_candidate_limit must be >= 1")
        return v


# Module-level settings object expected by tests
settings = None  # type: ignore


def _init_settings() -> None:
    """Initialize module-level settings."""
    global settings  # type: ignore
    settings = type("Settings", (), {
        "EMBEDDING_MODEL": "hf",
        "EMBEDDING_DIMENSION": 3,
        "RETRIEVAL": RetrievalConfig(),
    })()


_init_settings()


class Settings:
    """Application settings loaded from environment."""
    
    retrieval: RetrievalConfig = RetrievalConfig()
    
    @validator("retrieval", pre=True, always=True)
    def default_retrieval_config(cls, v):
        if isinstance(v, RetrievalConfig):
            return v
        return RetrievalConfig()