"""Health check schemas."""

from typing import Literal

from pydantic import BaseModel

ComponentStatus = Literal["ok", "error"]


class HealthComponent(BaseModel):
    status: ComponentStatus
    detail: str | None = None


class HealthResponse(BaseModel):
    status: ComponentStatus
    app_env: str
    version: str
    components: dict[str, HealthComponent]
