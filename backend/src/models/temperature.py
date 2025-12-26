"""TemperatureReading model for room temperature sensor data.

Stores temperature readings from sensors with timestamps.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, UUIDMixin, utc_now


class TemperatureReading(Base, UUIDMixin):
    """Room temperature sensor reading.

    Attributes:
        id: Internal unique identifier (UUID).
        value_celsius: Temperature in Celsius.
        recorded_at: Measurement timestamp.
        sensor_id: Sensor identifier.
    """

    __tablename__ = "temperature_readings"

    value_celsius: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
        index=True,
    )
    sensor_id: Mapped[str] = mapped_column(
        String(50),
        default="room1",
        nullable=False,
        index=True,
    )

    def __repr__(self) -> str:
        return f"<TemperatureReading(id={self.id!r}, value={self.value_celsius}°C, recorded_at={self.recorded_at!r})>"
