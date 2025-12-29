"""Base Pydantic schemas for API responses.

Provides common schemas used across multiple endpoints.
"""

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class ErrorResponse(BaseModel):
    """Standard error response schema."""

    error: str = Field(..., description="Error type/code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[dict[str, Any]] = Field(
        default=None, description="Additional error details"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error": "not_found",
                "message": "Resource not found",
                "details": {"id": "123"},
            }
        }
    )


class MessageResponse(BaseModel):
    """Simple message response schema."""

    message: str = Field(..., description="Response message")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "message": "Operation completed successfully",
            }
        }
    )


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: Literal["healthy", "degraded", "unhealthy"] = Field(
        ..., description="Overall health status"
    )
    timestamp: datetime = Field(..., description="Response timestamp")
    services: Optional[dict[str, str]] = Field(
        default=None, description="Individual service statuses"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "healthy",
                "timestamp": "2025-12-26T10:00:00Z",
                "services": {
                    "database": "ok",
                    "weather_api": "ok",
                    "temperature_sensor": "not_connected",
                },
            }
        }
    )


class SettingsResponse(BaseModel):
    """System settings response schema."""

    inactivity_timeout_seconds: int = Field(
        default=120, ge=30, le=600, description="Inactivity timeout in seconds"
    )
    display_density: Literal["compact", "standard"] = Field(
        default="standard", description="Display density mode"
    )
    brightness_ambient: int = Field(
        default=20, ge=0, le=255, description="Ambient brightness (0-255)"
    )
    brightness_active: int = Field(
        default=180, ge=0, le=255, description="Active brightness (0-255)"
    )
    location_lat: Optional[float] = Field(
        default=None, ge=-90, le=90, description="Weather location latitude"
    )
    location_lon: Optional[float] = Field(
        default=None, ge=-180, le=180, description="Weather location longitude"
    )
    night_mode_start: Optional[str] = Field(
        default="22:00",
        pattern=r"^\d{2}:\d{2}$",
        description="Night mode start time (HH:MM)",
    )
    night_mode_end: Optional[str] = Field(
        default="07:00",
        pattern=r"^\d{2}:\d{2}$",
        description="Night mode end time (HH:MM)",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "inactivity_timeout_seconds": 120,
                "display_density": "standard",
                "brightness_ambient": 20,
                "brightness_active": 180,
                "location_lat": 37.7749,
                "location_lon": -122.4194,
                "night_mode_start": "22:00",
                "night_mode_end": "07:00",
            }
        }
    )


class UpdateSettingsRequest(BaseModel):
    """Request schema for updating settings."""

    inactivity_timeout_seconds: Optional[int] = Field(
        default=None, ge=30, le=600, description="Inactivity timeout in seconds"
    )
    display_density: Optional[Literal["compact", "standard"]] = Field(
        default=None, description="Display density mode"
    )
    brightness_ambient: Optional[int] = Field(
        default=None, ge=0, le=255, description="Ambient brightness (0-255)"
    )
    brightness_active: Optional[int] = Field(
        default=None, ge=0, le=255, description="Active brightness (0-255)"
    )
    location_lat: Optional[float] = Field(
        default=None, ge=-90, le=90, description="Weather location latitude"
    )
    location_lon: Optional[float] = Field(
        default=None, ge=-180, le=180, description="Weather location longitude"
    )
    night_mode_start: Optional[str] = Field(
        default=None,
        pattern=r"^\d{2}:\d{2}$",
        description="Night mode start time (HH:MM)",
    )
    night_mode_end: Optional[str] = Field(
        default=None,
        pattern=r"^\d{2}:\d{2}$",
        description="Night mode end time (HH:MM)",
    )
