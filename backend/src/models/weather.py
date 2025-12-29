"""WeatherData model for storing weather information.

Stores current weather and forecast data from Open-Meteo API.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, UUIDMixin, utc_now


class WeatherData(Base, UUIDMixin):
    """Weather data from Open-Meteo API.

    Attributes:
        id: Internal unique identifier (UUID).
        location_lat: Latitude of the weather location.
        location_lon: Longitude of the weather location.
        current_temp: Current temperature in Celsius.
        current_condition: Weather condition code from Open-Meteo.
        current_humidity: Current humidity percentage.
        current_wind_speed: Current wind speed in km/h.
        forecast_json: JSON string containing 5-day forecast data.
        fetched_at: Timestamp of last API fetch.
    """

    __tablename__ = "weather_data"

    location_lat: Mapped[float] = mapped_column(
        Numeric(9, 6),
        nullable=False,
    )
    location_lon: Mapped[float] = mapped_column(
        Numeric(9, 6),
        nullable=False,
    )
    current_temp: Mapped[float] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )
    current_condition: Mapped[str] = mapped_column(
        String(50),
        nullable=True,
    )
    current_humidity: Mapped[int] = mapped_column(
        nullable=True,
    )
    current_wind_speed: Mapped[float] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )
    is_day: Mapped[bool] = mapped_column(
        Boolean,
        nullable=True,
        default=True,
    )
    forecast_json: Mapped[str] = mapped_column(
        Text,
        nullable=True,
    )
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<WeatherData(id={self.id!r}, "
            f"lat={self.location_lat!r}, lon={self.location_lon!r}, "
            f"temp={self.current_temp!r})>"
        )
