from functools import lru_cache

from pydantic import Field, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Measurements Analytics Service"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@db:5432/measurements",
        description="SQLAlchemy async database URL.",
    )
    redis_url: RedisDsn = "redis://redis:6379/0"
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None
    task_result_ttl_seconds: int = 86_400

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
        extra="ignore",
    )

    @property
    def resolved_celery_broker_url(self) -> str:
        return self.celery_broker_url or str(self.redis_url)

    @property
    def resolved_celery_result_backend(self) -> str:
        return self.celery_result_backend or str(self.redis_url)


@lru_cache
def get_settings() -> Settings:
    return Settings()
