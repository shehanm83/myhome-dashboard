"""Pydantic schemas for Reminder API endpoints.

Provides request and response schemas for reminders.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ReminderBase(BaseModel):
    """Base schema for Reminder data."""

    message: str = Field(
        ..., min_length=1, max_length=500, description="Reminder text"
    )
    due_at: datetime = Field(..., description="Due date/time (UTC)")


class CreateReminderRequest(ReminderBase):
    """Request schema for creating a new reminder."""

    @field_validator("due_at")
    @classmethod
    def due_at_must_be_future(cls, v: datetime) -> datetime:
        """Validate that due_at is in the future."""
        if v.tzinfo is None:
            from datetime import timezone
            v = v.replace(tzinfo=timezone.utc)
        if v < datetime.now(v.tzinfo):
            raise ValueError("due_at must be in the future")
        return v

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "message": "Pick up groceries",
                "due_at": "2025-12-27T15:00:00Z",
            }
        }
    )


class Reminder(BaseModel):
    """Response schema for Reminder.

    Represents a reminder from the database.
    """

    id: str = Field(..., description="Internal unique identifier (UUID)")
    message: str = Field(..., max_length=500, description="Reminder text")
    due_at: datetime = Field(..., description="Due date/time (UTC)")
    is_active: bool = Field(..., description="Whether reminder is active")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "message": "Pick up groceries",
                "due_at": "2025-12-27T15:00:00Z",
                "is_active": True,
            }
        },
    )


class RemindersResponse(BaseModel):
    """Response schema for list of reminders."""

    reminders: list[Reminder] = Field(
        default_factory=list, description="List of reminders"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "reminders": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "message": "Pick up groceries",
                        "due_at": "2025-12-27T15:00:00Z",
                        "is_active": True,
                    }
                ]
            }
        }
    )
