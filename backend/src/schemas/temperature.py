"""Pydantic schemas for Temperature API endpoints.

Provides request and response schemas for temperature readings.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class TemperatureReading(BaseModel):
    """Schema for a temperature reading.

    Represents a single temperature measurement from a sensor.
    """

    value_celsius: float = Field(
        ..., ge=-50, le=100, description="Temperature in Celsius"
    )
    recorded_at: datetime = Field(..., description="Measurement timestamp")
    sensor_id: Optional[str] = Field(
        default="room1", description="Sensor identifier"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "value_celsius": 22.5,
                "recorded_at": "2025-12-26T10:30:00Z",
                "sensor_id": "room1",
            }
        },
    )


class TemperatureResponse(BaseModel):
    """Response schema for temperature endpoint.

    Wraps the latest temperature reading.
    """

    reading: Optional[TemperatureReading] = Field(
        default=None, description="Latest temperature reading"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "reading": {
                    "value_celsius": 22.5,
                    "recorded_at": "2025-12-26T10:30:00Z",
                    "sensor_id": "room1",
                }
            }
        }
    )
