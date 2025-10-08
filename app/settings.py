from __future__ import annotations

from typing import Any, Dict, List
from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ========= App =========
    APP_ENV: str = Field("development", description="development|staging|production")
    LOG_LEVEL: str = Field("INFO", description="DEBUG|INFO|WARNING|ERROR")
    DEFAULT_TIMEZONE: str = Field("Asia/Kathmandu")
    PRINT_SETTINGS_ON_STARTUP: bool = Field(False)

    # ========= Auth (JWT) =========
    JWT_SECRET: str = Field(..., description="HMAC secret for dev; use KMS in prod")
    JWT_ALG: str = Field("HS256")
    JWT_TTL_SECONDS: int = Field(3600)
    JWT_ISS: str = Field("auth")
    JWT_AUD: str = Field("api")

    # ========= MongoDB =========
    MONGODB_URI: str = Field("mongodb://localhost:27017")
    MONGODB_DB_NAME: str = Field("multi_tenant_sales")

    # ========= Gemini (Developer API) =========
    GEMINI_API_KEY: str = Field(..., description="Gemini/Google API key (Developer API)")
    LLM_MODEL: str = Field("gemini-2.5-flash")
    EMBED_MODEL: str = Field("gemini-embedding-001")
    EMBED_OUTPUT_DIM: int = Field(768)

    # ========= Pinecone =========
    PINECONE_API_KEY: str = Field(..., description="Pinecone API key")
    PINECONE_INDEX: str = Field("kb-embeddings")

    # ========= Google Calendar (OAuth) =========
    GOOGLE_CALENDAR_AUTH_MODE: str = Field("oauth", description="oauth only for this task")
    GOOGLE_OAUTH_CLIENT_ID: str = Field(...)
    GOOGLE_OAUTH_CLIENT_SECRET: str = Field(...)
    GOOGLE_OAUTH_REDIRECT_URI: str = Field(...)

    # ========= Email Provider =========
    EMAIL_PROVIDER: str = Field("sendgrid", description="sendgrid|ses")
    EMAIL_FROM_NAME: str = Field("Sales Bot")
    EMAIL_FROM_ADDRESS: str = Field("bot@example.com")
    SENDGRID_API_KEY: str = Field("", description="Required if EMAIL_PROVIDER=sendgrid")
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    
settings = Settings()
