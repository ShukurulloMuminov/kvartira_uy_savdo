from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Barcha muhit sozlamalari .env fayldan o'qiladi (12-factor app tamoyili)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Bot ---
    BOT_TOKEN: str
    BOT_PARSE_MODE: str = "HTML"

    # --- Admins ---
    ADMIN_IDS: str = ""

    # --- Sponsor / majburiy obuna ---
    SPONSOR_CHANNEL_ID: int
    SPONSOR_CHANNEL_USERNAME: str
    FORCE_SUBSCRIBE_ENABLED: bool = True

    # --- Database ---
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "realestate_bot"

    # --- Redis ---
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # --- App ---
    LISTING_LIFETIME_DAYS: int = 30
    MAX_PHOTOS_PER_LISTING: int = 10
    MAX_ACTIVE_LISTINGS_FREE_USER: int = 3
    LOG_LEVEL: str = "INFO"
    ENVIRONMENT: str = "production"

    @property
    def admin_ids(self) -> set[int]:
        return {int(x) for x in self.ADMIN_IDS.split(",") if x.strip()}

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def sync_database_url(self) -> str:
        """Alembic uchun sinxron drayver bilan URL."""
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def redis_url(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
