"""ASGI entrypoint for the FastAPI application."""

from app.api.app import create_app

app = create_app()
