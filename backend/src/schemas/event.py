"""Pydantic schemas for Event API endpoints.

Provides request and response schemas for calendar events.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class EventBase(BaseModel):
    """Base schema for Event data."""

    title: str = Field(..., max_length=500, description="Event title/summary")
    start_time: datetime = Field(..., description="Event start time (UTC)")
    end_time: datetime = Field(..., description="Event end time (UTC)")
    all_day: bool = Field(default=False, description="Whether this is an all-day event")
    calendar_id: Optional[str] = Field(
        default=None, max_length=255, description="Source Google Calendar ID"
    )


class Event(EventBase):
    """Response schema for Event.

    Represents a calendar event from the database.
    """

    id: str = Field(..., description="Internal unique identifier (UUID)")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Team Meeting",
                "start_time": "2025-12-26T10:00:00Z",
                "end_time": "2025-12-26T11:00:00Z",
                "all_day": False,
                "calendar_id": "primary",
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
