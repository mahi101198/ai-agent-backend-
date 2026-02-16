"""
Core configuration module for the AI-powered ecommerce support backend.
Loads environment variables and provides application settings.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Google Gemini API Configuration
    GOOGLE_API_KEY: str
    
    # Firebase Configuration
    FIREBASE_SERVICE_ACCOUNT_PATH: str
    
    # Model Configuration
    MODEL_NAME: str = "gemini-1.5-pro"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Uses lru_cache to ensure singleton pattern.
    """
    return Settings()
