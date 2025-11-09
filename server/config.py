"""Configuration management using environment variables."""

import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Reddit API credentials (required)
    reddit_client_id: str
    reddit_client_secret: str
    reddit_user_agent: str = "TopicAnalyzer/1.0 (by u/topicanalyzer)"

    # OpenAI API (optional)
    openai_api_key: Optional[str] = None

    # Server configuration
    port: int = 8000
    allow_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    def get_origins_list(self) -> list[str]:
        """Parse ALLOW_ORIGINS into a list."""
        return [origin.strip() for origin in self.allow_origins.split(",")]


# Global settings instance
settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create settings instance."""
    global settings
    if settings is None:
        settings = Settings()
    return settings
