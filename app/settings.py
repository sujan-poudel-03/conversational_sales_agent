from __future__ import annotations

import os
from typing import Any, Dict, List
from pydantic import BaseSettings, Field, root_validator, validator


class Settings(BaseSettings):
    # ========= App =========
    APP_ENV: str = Field("development", description="development|staging|production")
    LOG_LEVEL: str = Field("INFO", description="DEBUG|INFO|WARNING|ERROR")
    DEFAULT_TIMEZONE: str = Field("Asia/Kathmandu")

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

    GOOGLE_GENAI_USE_VERTEXAI: bool = Field(False)
    GOOGLE_CLOUD_PROJECT: str = Field("")
    GOOGLE_CLOUD_LOCATION: str = Field("us-central1")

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
    AWS_ACCESS_KEY_ID: str = Field("", description="Required if EMAIL_PROVIDER=ses")
    AWS_SECRET_ACCESS_KEY: str = Field("", description="Required if EMAIL_PROVIDER=ses")
    AWS_REGION: str = Field("us-east-1")

    class Config:
        env_file = ".env"
        case_sensitive = False

    @validator("APP_ENV")
    def _app_env_ok(cls, v: str) -> str:
        if v not in {"development", "staging", "production"}:
            raise ValueError("APP_ENV must be development|staging|production")
        return v

    @validator("GOOGLE_CALENDAR_AUTH_MODE")
    def _calendar_mode_ok(cls, v: str) -> str:
        if v != "oauth":
            raise ValueError("For this task, GOOGLE_CALENDAR_AUTH_MODE must be 'oauth'")
        return v

    @validator("EMBED_OUTPUT_DIM")
    def _dim_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("EMBED_OUTPUT_DIM must be positive")
        return v

    @root_validator
    def _validate_llm_and_embedding_surface(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        use_vertex = values.get("GOOGLE_GENAI_USE_VERTEXAI", False)
        if use_vertex:
            raise ValueError("This task uses the Gemini Developer API (not Vertex). Set GOOGLE_GENAI_USE_VERTEXAI=false.")
        if not values.get("GEMINI_API_KEY"):
            raise ValueError("GEMINI_API_KEY is required.")
        return values

    @root_validator
    def _validate_pinecone(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        if not values.get("PINECONE_API_KEY"):
            raise ValueError("PINECONE_API_KEY is required.")
        if not values.get("PINECONE_INDEX"):
            raise ValueError("PINECONE_INDEX is required.")
        return values

    @root_validator
    def _validate_calendar_oauth(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        if not (values.get("GOOGLE_OAUTH_CLIENT_ID") and values.get("GOOGLE_OAUTH_CLIENT_SECRET") and values.get("GOOGLE_OAUTH_REDIRECT_URI")):
            raise ValueError("Google OAuth requires CLIENT_ID, CLIENT_SECRET, and REDIRECT_URI.")
        return values

    @root_validator
    def _validate_email_provider(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        provider = values.get("EMAIL_PROVIDER", "sendgrid").lower()
        if provider == "sendgrid":
            if not values.get("SENDGRID_API_KEY"):
                raise ValueError("SENDGRID_API_KEY is required when EMAIL_PROVIDER=sendgrid.")
        elif provider == "ses":
            if not (values.get("AWS_ACCESS_KEY_ID") and values.get("AWS_SECRET_ACCESS_KEY")):
                raise ValueError("AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY are required when EMAIL_PROVIDER=ses.")
        else:
            raise ValueError("EMAIL_PROVIDER must be 'sendgrid' or 'ses'.")
        return values

    def public(self) -> Dict[str, Any]:
        secret_keys: List[str] = [
            "JWT_SECRET", "GEMINI_API_KEY", "PINECONE_API_KEY", "SENDGRID_API_KEY",
            "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "GOOGLE_OAUTH_CLIENT_SECRET",
        ]
        data = self.dict()
        for k in secret_keys:
            if data.get(k):
                data[k] = "***"
        return data


settings = Settings()

if os.getenv("PRINT_SETTINGS_ON_STARTUP", "false").lower() == "true":
    from pprint import pformat
    print("[settings] loaded:\n", pformat(settings.public()))
