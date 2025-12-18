"""Configuration management using pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Telegram Bot
    telegram_bot_token: str

    # Google Gemini API
    gemini_api_key: str

    # Webhook settings
    webhook_url: str
    webhook_secret: str = ""
    webhook_port: int = 8080

    # Gemini model names
    gemini_router_model: str = "gemini-2.5-flash-lite"
    gemini_analyzer_model: str = "gemini-2.5-flash"

    # Data storage
    data_dir: str = "data"


def get_settings() -> Settings:
    """Get application settings singleton."""
    return Settings()

