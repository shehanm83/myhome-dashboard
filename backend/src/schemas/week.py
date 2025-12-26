"""Pydantic schemas for Week API endpoint.

Provides request and response schemas for the weekly calendar view.
"""

from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.event import DayEvents


class WeekResponse(BaseModel):
    """Response schema for weekly calendar view.

    Contains 7 days of events starting from the current week.
    """

    week_start: str = Field(..., description="Start date of the week (YYYY-MM-DD)")
    week_end: str = Field(..., description="End date of the week (YYYY-MM-DD)")
    days: List[DayEvents] = Field(
        ..., min_length=7, max_length=7, description="7 days of events"
    )
    fetched_at: datetime = Field(..., description="Timestamp when data was fetched")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "week_start": "2025-12-22",
                "week_end": "2025-12-28",
                "days": [
                    {
                        "date": "2025-12-22",
                        "is_today": False,
                        "events": [
                            {
                                "id": "123e4567-e89b-12d3-a456-426614174000",
                                "title": "Team Meeting",
                                "start_time": "2025-12-22T10:00:00Z",
                                "all_day": False,
                            }
                        ],
                    },
                    {"date": "2025-12-23", "is_today": False, "events": []},
                    {"date": "2025-12-24", "is_today": False, "events": []},
                    {"date": "2025-12-25", "is_today": False, "events": []},
                    {"date": "2025-12-26", "is_today": True, "events": []},
                    {"date": "2025-12-27", "is_today": False, "events": []},
                    {"date": "2025-12-28", "is_today": False, "events": []},
                ],
                "fetched_at": "2025-12-26T15:30:00Z",
            }
        }
    )
