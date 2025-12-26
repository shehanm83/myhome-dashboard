"""SystemSettings model for key-value configuration storage.

Stores configurable settings as key-value pairs with timestamps.
"""

from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, utc_now


class SystemSettings(Base):
    """Key-value store for configurable settings.

    Attributes:
        key: Setting key (primary key).
        value: Setting value.
        updated_at: Last update timestamp.
    """

    __tablename__ = "system_settings"

    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<SystemSettings(key={self.key!r}, value={self.value!r})>"


# Default settings with their types and default values
DEFAULT_SETTINGS = {
    "inactivity_timeout_seconds": ("120", int),
    "display_density": ("standard", str),
    "brightness_ambient": ("20", int),
    "brightness_active": ("180", int),
    "location_lat": ("", float),
    "location_lon": ("", float),
    "night_mode_start": ("22:00", str),
    "night_mode_end": ("07:00", str),
    "calendar_sync_token": ("", str),
}


def get_typed_value(key: str, value: str):
    """Convert string value to appropriate type based on key.

    Args:
        key: Setting key.
        value: String value from database.

    Returns:
        Typed value (int, float, or str).
    """
    if key not in DEFAULT_SETTINGS:
        return value

    _, type_class = DEFAULT_SETTINGS[key]

    if not value:
        return None if type_class in (int, float) else value

    try:
        return type_class(value)
    except (ValueError, TypeError):
        return value
