"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the Tasks API."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://tasks:tasks@localhost:5432/tasks"


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()
