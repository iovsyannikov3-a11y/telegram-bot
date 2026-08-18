"""Shared pytest fixtures."""

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.app import create_app
from app.config.settings import AppEnv, Settings


@pytest.fixture
def settings() -> Settings:
    return Settings(
        app_env=AppEnv.TEST,
        debug=True,
        log_json=False,
        telegram_bot_token="123456:TEST-TOKEN",
        postgres_host="localhost",
        redis_host="localhost",
    )


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    return create_app(settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
