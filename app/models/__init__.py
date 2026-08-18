"""SQLAlchemy models.

Domain tables (users, debts, payments, ...) are introduced in later phases.
Alembic autogenerate relies on every model being imported here.
"""

from app.models.base import Base, TimestampMixin

__all__ = ["Base", "TimestampMixin"]
