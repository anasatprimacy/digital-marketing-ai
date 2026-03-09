import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    APP_NAME: str = "Primacy AI Marketing Backend"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/marketing_ai")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")
    SD_MODEL_PATH: str = os.getenv("SD_MODEL_PATH", "stabilityai/stable-diffusion-xl-base-1.0")
    
    # RAG specific settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "your-openai-api-key")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    PGVECTOR_CONNECTION_STRING: str = os.getenv(
        "PGVECTOR_CONNECTION_STRING", 
        "postgresql+psycopg2://postgres:postgres@localhost:5432/marketing_ai"
    )
    
    # Image Generation
    IMAGE_ENGINE: str = os.getenv("IMAGE_ENGINE", "local") # "local" or "gemini"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # Social Media Publishing Credentials
    LINKEDIN_ACCESS_TOKEN: str = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
    LINKEDIN_PERSON_URN: str = os.getenv("LINKEDIN_PERSON_URN", "")
    
    FB_PAGE_ACCESS_TOKEN: str = os.getenv("FB_PAGE_ACCESS_TOKEN", "")
    FB_PAGE_ID: str = os.getenv("FB_PAGE_ID", "")
    
    IG_ACCOUNT_ID: str = os.getenv("IG_ACCOUNT_ID", "")

    # CORS — comma-separated list of allowed origins
    # Production example: CORS_ORIGINS=https://app.primacy.com,https://primacyinfotech.com
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    class Config:
        env_file = ".env"


settings = Settings()

