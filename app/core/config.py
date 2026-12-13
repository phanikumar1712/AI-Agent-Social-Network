# API settings
API_V1_STR = "/api/v1"
PROJECT_NAME = "AI Agent Social Network"

# Embedding settings
EMBEDDING_PROVIDER = "huggingface"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
EMBEDDING_API_KEY = ""
EMBEDDING_TIMEOUT_SECONDS = 30
EMBEDDING_RETRY_COUNT = 3

# Retrieval settings
ANN_SEARCH_LIMIT = 100

# Exported constants for convenience (read-only)
class Settings:
    EMBEDDING_PROVIDER = "huggingface"
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION = 384
    EMBEDDING_API_KEY = ""
    EMBEDDING_TIMEOUT_SECONDS = 30
    EMBEDDING_RETRY_COUNT = 3
    ANN_SEARCH_LIMIT = 100

settings = Settings()
