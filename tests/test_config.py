from app.config.settings import AppEnv, Settings, TelegramMode


def test_database_url_is_built_from_components(settings: Settings) -> None:
    assert settings.database_url.startswith("postgresql+asyncpg://")
    assert settings.postgres_db in settings.database_url


def test_redis_url_includes_db_index() -> None:
    settings = Settings(redis_host="localhost", redis_port=6379, redis_db=3)
    assert settings.redis_url == "redis://localhost:6379/3"


def test_admin_ids_parse_from_comma_separated_env() -> None:
    assert Settings(admin_telegram_ids="1, 2,3").admin_telegram_ids == [1, 2, 3]  # type: ignore[arg-type]
    assert Settings(admin_telegram_ids="").admin_telegram_ids == []  # type: ignore[arg-type]


def test_defaults_are_configurable_not_hardcoded(settings: Settings) -> None:
    assert settings.pro_trial_days == 7
    assert settings.free_max_debts == 3
    assert settings.free_ai_analyses_per_month == 3
    assert settings.telegram_mode is TelegramMode.POLLING
    assert settings.app_env is AppEnv.TEST
    assert settings.is_production is False
