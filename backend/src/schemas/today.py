"""Pydantic schemas for Today API endpoint.

Provides response schema for the today dashboard view.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.event import Event
from src.schemas.reminder import Reminder
from src.schemas.temperature import TemperatureReading


class TodayResponse(BaseModel):
    """Response schema for /api/today endpoint.

    Contains today's events, active reminders, and current temperature.
    """

    events: list[Event] = Field(
        default_factory=list,
        max_length=6,
        description="Today's events (max 6 items)",
    )
    reminders: list[Reminder] = Field(
        default_factory=list,
        max_length=6,
        description="Active reminders (max 6 items)",
    )
    temperature: Optional[TemperatureReading] = Field(
        default=None, description="Current room temperature"
    )
    fetched_at: datetime = Field(..., description="Response timestamp")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "events": [
                    {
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
                ],
                "reminders": [
                    {
                        "id": "987fcdeb-51a2-3c4d-e5f6-789012345678",
                        "message": "Pick up groceries",
                        "due_at": "2025-12-26T15:00:00Z",
                        "is_active": True,
                    }
                ],
                "temperature": {
                    "value_celsius": 22.5,
                    "recorded_at": "2025-12-26T10:30:00Z",
                    "sensor_id": "room1",
                },
                "fetched_at": "2025-12-26T10:35:00Z",
            }
        }
    )
