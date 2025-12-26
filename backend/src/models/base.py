"""Base SQLAlchemy model class.

Provides a declarative base class with common functionality for all models.
"""

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def generate_uuid() -> str:
    """Generate a UUID string for primary keys."""
    return str(uuid.uuid4())


def utc_now() -> datetime:
    """Get current UTC datetime."""
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models.

    Provides common configuration and type annotation mappings.
    """

    type_annotation_map = {
        str: String(255),
    }


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )


class UUIDMixin:
    """Mixin that adds a UUID primary key."""

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid,
    )


def model_to_dict(model: Any) -> dict:
    """Convert a SQLAlchemy model instance to a dictionary.

    Args:
        model: SQLAlchemy model instance.

    Returns:
        Dictionary representation of the model.
    """
    return {
        column.name: getattr(model, column.name)
        for column in model.__table__.columns
    }
