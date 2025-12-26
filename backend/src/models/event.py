"""Event model for calendar events synced from Google Calendar.

Stores calendar events with their sync metadata.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, UUIDMixin, utc_now


class Event(Base, UUIDMixin):
    """Calendar event synced from Google Calendar.

    Attributes:
        id: Internal unique identifier (UUID).
        google_id: Google Calendar event ID.
        title: Event title/summary.
        start_time: Event start time (UTC).
        end_time: Event end time (UTC).
        all_day: Whether this is an all-day event.
        calendar_id: Source Google Calendar ID.
        synced_at: Last sync timestamp.
    """

    __tablename__ = "events"

    google_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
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
    calendar_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )
    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<Event(id={self.id!r}, title={self.title!r}, start_time={self.start_time!r})>"
