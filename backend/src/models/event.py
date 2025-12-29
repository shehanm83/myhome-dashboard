"""Event model for calendar events.

Stores calendar events in the local database.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, UUIDMixin, utc_now


class Event(Base, UUIDMixin, TimestampMixin):
    """Calendar event stored locally.

    Attributes:
        id: Internal unique identifier (UUID).
        title: Event title/summary.
        description: Optional event description.
        start_time: Event start time (UTC).
        end_time: Event end time (UTC).
        all_day: Whether this is an all-day event.
        location: Optional event location.
        created_at: Creation timestamp (from TimestampMixin).
        updated_at: Last update timestamp (from TimestampMixin).
    """

    __tablename__ = "events"

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )
    end_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    all_day: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    location: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
    )

    def __repr__(self) -> str:
        return f"<Event(id={self.id!r}, title={self.title!r}, start_time={self.start_time!r})>"
