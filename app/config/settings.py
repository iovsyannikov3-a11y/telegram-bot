"""Application configuration loaded from environment variables."""

from enum import StrEnum
from functools import lru_cache
from typing import Annotated

from pydantic import Field, PostgresDsn, RedisDsn, computed_field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class AppEnv(StrEnum):
    LOCAL = "local"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"


class TelegramMode(StrEnum):
    POLLING = "polling"
    WEBHOOK = "webhook"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: AppEnv = AppEnv.LOCAL
    debug: bool = False
    log_level: str = "INFO"
    log_json: bool = True

    telegram_bot_token: str = ""
    telegram_mode: TelegramMode = TelegramMode.POLLING
    telegram_webhook_url: str = ""
    telegram_webhook_secret: str = ""
    telegram_webhook_path: str = "/api/telegram/webhook"

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "debtbot"
    postgres_password: str = "debtbot"
    postgres_db: str = "debtbot"
    db_echo: bool = False
    db_pool_size: int = 10
    db_max_overflow: int = 5

    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: str = ""

    pro_trial_days: int = 7
    pro_price_rub: int = 299
    free_max_debts: int = 3
    free_ai_analyses_per_month: int = 3
    default_calc_horizon_days: int = 30
    max_user_message_length: int = 1000

    ai_provider: str = "mock"
    ai_api_key: str = ""
    ai_model: str = ""

    payment_provider: str = "mock"
    payment_provider_token: str = ""

    admin_api_token: str = ""
    admin_telegram_ids: Annotated[list[int], NoDecode] = Field(default_factory=list)

    @field_validator("admin_telegram_ids", mode="before")
    @classmethod
    def _parse_admin_ids(cls, value: object) -> object:
        """Accept a comma-separated env value such as ``1,2,3``."""
        if isinstance(value, str):
            return [int(item) for item in value.split(",") if item.strip()]
        return value

    @computed_field  # type: ignore[prop-decorator]
    @property
    def database_url(self) -> str:
        return str(
            PostgresDsn.build(
                scheme="postgresql+asyncpg",
                username=self.postgres_user,
                password=self.postgres_password,
                host=self.postgres_host,
                port=self.postgres_port,
                path=self.postgres_db,
            )
        )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def redis_url(self) -> str:
        return str(
            RedisDsn.build(
                scheme="redis",
                password=self.redis_password or None,
                host=self.redis_host,
                port=self.redis_port,
                path=str(self.redis_db),
            )
        )

    @property
    def is_production(self) -> bool:
        return self.app_env is AppEnv.PRODUCTION


@lru_cache
def get_settings() -> Settings:
    return Settings()
