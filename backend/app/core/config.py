from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_prefix="NETASSURE_",
        env_file=".env",
        extra="ignore",
    )

    APP_NAME: str = "NetAssure"
    VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DB_URL: str = "sqlite:///./netassure.db"

    # Security & limits
    JWT_SECRET: str = "netassure-mvp-secret-key-change-in-prod"
    MAX_UPLOAD_BYTES: int = 2097152  # 2 MB cap per architecture spec

    # AI configuration
    AI_PROVIDER: str = "heuristic"
    OLLAMA_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"
    OLLAMA_EMBED_MODEL: str = "nomic-embed-text"
    ALLOW_REMOTE_LLM: bool = False
    
    # RAG configuration
    RAG_ENABLED: bool = True
    CHROMA_DB_DIR: str = "./data/chroma"
    KNOWLEDGE_DIR: str = "./backend/knowledge"

    # Directories
    DATA_DIR: str = str(Path(__file__).resolve().parent.parent.parent.parent / "data")


settings = Settings()
