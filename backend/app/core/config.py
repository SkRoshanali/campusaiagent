import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "CodePath"
    API_V1_STR: str = "/api/v1"
    
    # Database - PostgreSQL with Neon
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/codepath"
    
    # JWT Security
    SECRET_KEY: str = "supersecretkeychangeinproduction"  # Change in production
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Gemini API Key
    GEMINI_API_KEY: str = ""
    
    # Rate Limiting (Requests per minute per user)
    CHAT_RATE_LIMIT: int = 15
    
    # Smart Nudge Config
    NUDGE_PROBLEM_INTERVAL: int = 10
    INACTIVITY_DAYS_LIMIT: int = 5
    
    # Frontend URL for CORS
    FRONTEND_URL: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

settings = Settings()
