"""Pydantic schemas for Month API endpoint.

Provides request and response schemas for the monthly calendar view.
"""

from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class MonthDay(BaseModel):
    """Day entry in the monthly calendar grid.

    Contains minimal information for the month grid display.
    """

    date: str = Field(..., description="Date in YYYY-MM-DD format")
    day_of_month: int = Field(..., ge=1, le=31, description="Day number (1-31)")
    is_today: bool = Field(default=False, description="Whether this is today")
    is_current_month: bool = Field(
        default=True, description="Whether this day is in the displayed month"
    )
    has_events: bool = Field(default=False, description="Whether day has any events")
    event_count: int = Field(default=0, ge=0, description="Number of events on this day")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "date": "2025-12-26",
                "day_of_month": 26,
                "is_today": True,
                "is_current_month": True,
                "has_events": True,
                "event_count": 3,
            }
        }
    )


class MonthWeek(BaseModel):
    """A week row in the monthly calendar grid.

    Contains 7 days (Sunday to Saturday or Monday to Sunday).
    """

    days: List[MonthDay] = Field(
        ..., min_length=7, max_length=7, description="7 days in this week"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "days": [
                    {"date": "2025-12-22", "day_of_month": 22, "is_today": False, "is_current_month": True, "has_events": True, "event_count": 1},
                    {"date": "2025-12-23", "day_of_month": 23, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                    {"date": "2025-12-24", "day_of_month": 24, "is_today": False, "is_current_month": True, "has_events": True, "event_count": 2},
                    {"date": "2025-12-25", "day_of_month": 25, "is_today": False, "is_current_month": True, "has_events": True, "event_count": 1},
                    {"date": "2025-12-26", "day_of_month": 26, "is_today": True, "is_current_month": True, "has_events": False, "event_count": 0},
                    {"date": "2025-12-27", "day_of_month": 27, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                    {"date": "2025-12-28", "day_of_month": 28, "is_today": False, "is_current_month": True, "has_events": True, "event_count": 1},
                ]
            }
        }
    )


class MonthResponse(BaseModel):
    """Response schema for monthly calendar view.

    Contains calendar grid with event indicators for each day.
    """

    year: int = Field(..., description="Year being displayed")
    month: int = Field(..., ge=1, le=12, description="Month being displayed (1-12)")
    month_name: str = Field(..., description="Full month name (e.g., 'December')")
    weeks: List[MonthWeek] = Field(
        ..., min_length=4, max_length=6, description="4-6 weeks of the month grid"
    )
    fetched_at: datetime = Field(..., description="Timestamp when data was fetched")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "year": 2025,
                "month": 12,
                "month_name": "December",
                "weeks": [
                    {
                        "days": [
                            {"date": "2025-12-01", "day_of_month": 1, "is_today": False, "is_current_month": True, "has_events": True, "event_count": 1},
                            {"date": "2025-12-02", "day_of_month": 2, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                            {"date": "2025-12-03", "day_of_month": 3, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                            {"date": "2025-12-04", "day_of_month": 4, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                            {"date": "2025-12-05", "day_of_month": 5, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                            {"date": "2025-12-06", "day_of_month": 6, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                            {"date": "2025-12-07", "day_of_month": 7, "is_today": False, "is_current_month": True, "has_events": False, "event_count": 0},
                        ]
                    }
                ],
                "fetched_at": "2025-12-26T15:30:00Z",
            }
        }
    )
