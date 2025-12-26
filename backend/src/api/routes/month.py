"""Monthly calendar API endpoint.

Provides month calendar grid with event indicators.
"""

import calendar
from datetime import datetime, time, timedelta, timezone
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.event import Event
from src.schemas.month import MonthDay, MonthResponse, MonthWeek

router = APIRouter(prefix="/month", tags=["Dashboard Views"])


def get_month_grid(year: int, month: int) -> list[list[datetime]]:
    """Generate a month calendar grid.

    Returns a list of weeks, where each week is a list of 7 dates.
    Weeks start on Monday.

    Args:
        year: The year.
        month: The month (1-12).

    Returns:
        List of weeks, each containing 7 date objects.
    """
    # Get first day of month and how many days
    first_day = datetime(year, month, 1, tzinfo=timezone.utc)
    _, num_days = calendar.monthrange(year, month)
    last_day = datetime(year, month, num_days, tzinfo=timezone.utc)

    # Find Monday before or on the first day of month
    days_since_monday = first_day.weekday()
    grid_start = first_day - timedelta(days=days_since_monday)

    # Find Sunday on or after the last day of month
    days_until_sunday = 6 - last_day.weekday()
    grid_end = last_day + timedelta(days=days_until_sunday)

    # Build the grid
    weeks = []
    current = grid_start
    while current <= grid_end:
        week = []
        for _ in range(7):
            week.append(current)
            current += timedelta(days=1)
        weeks.append(week)

    return weeks


@router.get(
    "",
    response_model=MonthResponse,
    summary="Get monthly calendar data",
    description="Returns calendar grid with event indicators for the month",
)
async def get_month_data(
    db: Annotated[Session, Depends(get_db)],
    year: Annotated[
        Optional[int],
        Query(description="Year to display (defaults to current)"),
    ] = None,
    month: Annotated[
        Optional[int],
        Query(ge=1, le=12, description="Month to display (1-12, defaults to current)"),
    ] = None,
) -> MonthResponse:
    """Get monthly calendar overview with event indicators.

    Args:
        db: Database session.
        year: Year to display. Defaults to current year.
        month: Month to display (1-12). Defaults to current month.

    Returns:
        MonthResponse with calendar grid and event indicators.
    """
    now = datetime.now(timezone.utc)
    today_date = now.date()

    # Default to current month if not specified
    if year is None:
        year = now.year
    if month is None:
        month = now.month

    # Get month name
    month_name = calendar.month_name[month]

    # Generate calendar grid
    grid = get_month_grid(year, month)

    # Get the date range for the entire grid (for event query)
    grid_start = datetime.combine(grid[0][0].date(), time.min, tzinfo=timezone.utc)
    grid_end = datetime.combine(grid[-1][-1].date(), time.max, tzinfo=timezone.utc)

    # Query event counts per date
    event_counts = (
        db.query(
            func.date(Event.start_time).label("event_date"),
            func.count(Event.id).label("count"),
        )
        .filter(
            Event.start_time >= grid_start,
            Event.start_time <= grid_end,
        )
        .group_by(func.date(Event.start_time))
        .all()
    )

    # Build lookup dict
    event_count_by_date: dict[str, int] = {
        str(row.event_date): row.count for row in event_counts
    }

    # Build response
    weeks = []
    for week_dates in grid:
        days = []
        for dt in week_dates:
            date_str = dt.date().isoformat()
            event_count = event_count_by_date.get(date_str, 0)

            days.append(
                MonthDay(
                    date=date_str,
                    day_of_month=dt.day,
                    is_today=dt.date() == today_date,
                    is_current_month=dt.month == month,
                    has_events=event_count > 0,
                    event_count=event_count,
                )
            )
        weeks.append(MonthWeek(days=days))

    return MonthResponse(
        year=year,
        month=month,
        month_name=month_name,
        weeks=weeks,
        fetched_at=now,
    )
