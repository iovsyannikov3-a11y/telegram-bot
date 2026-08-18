from fastapi import APIRouter

from app.api.routers import health, telegram

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(telegram.router)

__all__ = ["api_router"]
