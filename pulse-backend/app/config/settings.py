from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    secret_key: str = Field(..., alias="SECRET_KEY")
    anthropic_api_key: str = Field(..., alias="ANTHROPIC_API_KEY")
    database_url: str = Field("sqlite:///./pulse.db", alias="DATABASE_URL")

    cors_origins: List[AnyHttpUrl] = Field(default_factory=list, alias="CORS_ORIGINS")

    ict_threshold: int = Field(3, alias="ICT_THRESHOLD")
    log_encryption_key: str = Field(..., alias="LOG_ENCRYPTION_KEY")
    log_retention_days: int = Field(90, alias="LOG_RETENTION_DAYS")
    jwt_expiry_minutes: int = Field(60, alias="JWT_EXPIRY_MINUTES")
    rate_limit_per_minute: int = Field(60, alias="RATE_LIMIT_PER_MINUTE")
    environment: str = Field("development", alias="ENVIRONMENT")
    api_key_fallback: str = Field(..., alias="API_KEY_FALLBACK")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()

