from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
from app.core.branding import APP_NAME

class Settings(BaseSettings):
    PROJECT_NAME: str = APP_NAME
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Environment & Demo settings
    DEBUG: bool = True
    DEMO_MODE: bool = True  # Allows full functional app without external API keys
    
    # Database
    # Defaults to local SQLite for instant zero-config startup; easily overridden with PostgreSQL/Supabase
    DATABASE_URL: str = "sqlite:///./rove.db"
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "*"
    ]
    
    # AI Vision Provider ("mock", "gemini", "custom")
    AI_VISION_PROVIDER: str = "mock"
    AI_API_KEY: str = ""
    
    # Storage provider ("local", "supabase", "s3")
    STORAGE_PROVIDER: str = "local"
    STORAGE_UPLOAD_DIR: str = "uploads"
    
    # Map Provider ("demo_leaflet", "mapbox", "google")
    MAP_PROVIDER: str = "demo_leaflet"
    MAP_API_KEY: str = ""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow"
    )

settings = Settings()
