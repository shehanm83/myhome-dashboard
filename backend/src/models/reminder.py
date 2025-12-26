"""Reminder model for user-created reminders.

Stores reminders with due dates and active status.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, UUIDMixin


class Reminder(Base, UUIDMixin, TimestampMixin):
    """User-created reminder with due date/time.

    Attributes:
        id: Internal unique identifier (UUID).
        message: Reminder text.
        due_at: Due date/time (UTC).
        is_active: Whether reminder is active (not dismissed).
        created_at: Creation timestamp.
        updated_at: Last update timestamp.
    """

    __tablename__ = "reminders"

    message: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    due_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
    )

    def __repr__(self) -> str:
        return f"<Reminder(id={self.id!r}, message={self.message!r}, due_at={self.due_at!r})>"
