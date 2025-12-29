"""Pydantic schemas for Event API endpoints.

Provides request and response schemas for calendar events.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventBase(BaseModel):
    """Base schema for Event data."""

    title: str = Field(..., min_length=1, max_length=500, description="Event title/summary")
    description: Optional[str] = Field(default=None, max_length=2000, description="Event description")
    start_time: datetime = Field(..., description="Event start time (UTC)")
    end_time: datetime = Field(..., description="Event end time (UTC)")
    all_day: bool = Field(default=False, description="Whether this is an all-day event")
    location: Optional[str] = Field(default=None, max_length=500, description="Event location")

    @field_validator("end_time")
    @classmethod
    def end_time_must_be_after_start(cls, v: datetime, info) -> datetime:
        """Validate that end_time is >= start_time."""
        if "start_time" in info.data and v < info.data["start_time"]:
            raise ValueError("end_time must be greater than or equal to start_time")
        return v


class EventCreate(EventBase):
    """Request schema for creating an Event."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Team Meeting",
                "description": "Weekly sync meeting",
                "start_time": "2025-12-26T10:00:00Z",
                "end_time": "2025-12-26T11:00:00Z",
                "all_day": False,
                "location": "Conference Room A",
            }
        },
    )


class EventUpdate(BaseModel):
    """Request schema for updating an Event.

    All fields are optional for partial updates.
    """

    title: Optional[str] = Field(default=None, min_length=1, max_length=500, description="Event title/summary")
    description: Optional[str] = Field(default=None, max_length=2000, description="Event description")
    start_time: Optional[datetime] = Field(default=None, description="Event start time (UTC)")
    end_time: Optional[datetime] = Field(default=None, description="Event end time (UTC)")
    all_day: Optional[bool] = Field(default=None, description="Whether this is an all-day event")
    location: Optional[str] = Field(default=None, max_length=500, description="Event location")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Updated Team Meeting",
                "end_time": "2025-12-26T12:00:00Z",
            }
        },
    )


class Event(EventBase):
    """Response schema for Event.

    Represents a calendar event from the database.
    """

    id: str = Field(..., description="Internal unique identifier (UUID)")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Team Meeting",
                "description": "Weekly sync meeting",
                "start_time": "2025-12-26T10:00:00Z",
                "end_time": "2025-12-26T11:00:00Z",
                "all_day": False,
                "location": "Conference Room A",
                "created_at": "2025-12-25T12:00:00Z",
                "updated_at": "2025-12-25T12:00:00Z",
            }
        },
    )


class EventSummary(BaseModel):
    """Summarized event for week/month views.

    Contains minimal event information for compact display.
    """

    id: str = Field(..., description="Internal unique identifier (UUID)")
    title: str = Field(..., max_length=100, description="Event title (may be truncated)")
    start_time: datetime = Field(..., description="Event start time (UTC)")
    all_day: Optional[bool] = Field(
        default=False, description="Whether this is an all-day event"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Team Meeting",
                "start_time": "2025-12-26T10:00:00Z",
                "all_day": False,
            }
        },
    )


class DayEvents(BaseModel):
    """Events for a single day.

    Used in week/month calendar views.
    """

    date: str = Field(..., description="Date in YYYY-MM-DD format")
    is_today: Optional[bool] = Field(default=False, description="Whether this is today")
    events: list[EventSummary] = Field(
        default_factory=list, max_length=6, description="Events for this day"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "date": "2025-12-26",
                "is_today": True,
                "events": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "title": "Team Meeting",
                        "start_time": "2025-12-26T10:00:00Z",
                        "all_day": False,
                    }
                ],
            }
        }
    )
