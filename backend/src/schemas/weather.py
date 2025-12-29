"""Pydantic schemas for Weather API endpoints.

Provides request and response schemas for weather data.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class CurrentWeather(BaseModel):
    """Current weather conditions.

    Represents the current weather at the configured location.
    """

    temperature: float = Field(..., description="Temperature in Celsius")
    condition: str = Field(..., description="Weather condition code")
    condition_text: Optional[str] = Field(
        default=None, description="Human-readable weather condition"
    )
    humidity: Optional[int] = Field(
        default=None, ge=0, le=100, description="Humidity percentage"
    )
    wind_speed: Optional[float] = Field(
        default=None, ge=0, description="Wind speed in km/h"
    )
    is_day: bool = Field(
        default=True, description="True if daytime, False if nighttime"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "temperature": 22.5,
                "condition": "partly_cloudy",
                "condition_text": "Partly Cloudy",
                "humidity": 65,
                "wind_speed": 12.3,
                "is_day": True,
            }
        }
    )


class ForecastDay(BaseModel):
    """Weather forecast for a single day.

    Represents daily weather forecast data.
    """

    date: str = Field(..., description="Date in YYYY-MM-DD format")
    temp_max: float = Field(..., description="Maximum temperature in Celsius")
    temp_min: float = Field(..., description="Minimum temperature in Celsius")
    condition: str = Field(..., description="Weather condition code")
    condition_text: Optional[str] = Field(
        default=None, description="Human-readable weather condition"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "date": "2025-12-26",
                "temp_max": 25.0,
                "temp_min": 15.0,
                "condition": "sunny",
                "condition_text": "Sunny",
            }
        }
    )


class WeatherResponse(BaseModel):
    """Response schema for weather endpoint.

    Contains current weather and 5-day forecast.
    """

    current: CurrentWeather = Field(..., description="Current weather conditions")
    forecast: list[ForecastDay] = Field(
        ..., min_length=5, max_length=5, description="5-day weather forecast"
    )
    fetched_at: datetime = Field(..., description="Timestamp of last API fetch")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "current": {
                    "temperature": 22.5,
                    "condition": "partly_cloudy",
                    "condition_text": "Partly Cloudy",
                    "humidity": 65,
                    "wind_speed": 12.3,
                },
                "forecast": [
                    {
                        "date": "2025-12-26",
                        "temp_max": 25.0,
                        "temp_min": 15.0,
                        "condition": "sunny",
                        "condition_text": "Sunny",
                    },
                    {
                        "date": "2025-12-27",
                        "temp_max": 23.0,
                        "temp_min": 14.0,
                        "condition": "partly_cloudy",
                        "condition_text": "Partly Cloudy",
                    },
                    {
                        "date": "2025-12-28",
                        "temp_max": 20.0,
                        "temp_min": 12.0,
                        "condition": "rain",
                        "condition_text": "Rain",
                    },
                    {
                        "date": "2025-12-29",
                        "temp_max": 22.0,
                        "temp_min": 13.0,
                        "condition": "cloudy",
                        "condition_text": "Cloudy",
                    },
                    {
                        "date": "2025-12-30",
                        "temp_max": 24.0,
                        "temp_min": 16.0,
                        "condition": "sunny",
                        "condition_text": "Sunny",
                    },
                ],
                "fetched_at": "2025-12-26T10:00:00Z",
            }
        }
    )
