"""FastAPI dependency providers backed by the DI container."""

from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.container import Container
from app.infrastructure.database import Database
from app.infrastructure.redis import RedisClient


def get_container(request: Request) -> Container:
    container: Container = request.app.state.container
    return container


ContainerDep = Annotated[Container, Depends(get_container)]


def get_settings_dep(container: ContainerDep) -> Settings:
    return container.settings


def get_database(container: ContainerDep) -> Database:
    return container.database


def get_redis(container: ContainerDep) -> RedisClient:
    return container.redis


async def get_session(container: ContainerDep) -> AsyncIterator[AsyncSession]:
    async with container.database.session_factory() as session:
        yield session


SettingsDep = Annotated[Settings, Depends(get_settings_dep)]
DatabaseDep = Annotated[Database, Depends(get_database)]
RedisDep = Annotated[RedisClient, Depends(get_redis)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]
