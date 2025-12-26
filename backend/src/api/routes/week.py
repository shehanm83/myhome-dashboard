"""Weekly calendar API endpoint.

Provides 7-day calendar overview with event titles.
"""

from datetime import datetime, time, timedelta, timezone
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.event import Event
from src.schemas.event import DayEvents, EventSummary
from src.schemas.week import WeekResponse

router = APIRouter(prefix="/week", tags=["Dashboard Views"])


def get_week_boundaries(today: datetime) -> tuple[datetime, datetime]:
    """Get the start and end of the current week (Monday to Sunday).

    Args:
        today: Reference date.

    Returns:
        Tuple of (week_start, week_end) as datetime objects.
    """
    # Find Monday of current week
    days_since_monday = today.weekday()
    week_start = today - timedelta(days=days_since_monday)
    week_start = datetime.combine(week_start.date(), time.min, tzinfo=timezone.utc)

    # Find Sunday of current week
    week_end = week_start + timedelta(days=6)
    week_end = datetime.combine(week_end.date(), time.max, tzinfo=timezone.utc)

    return week_start, week_end


@router.get(
    "",
    response_model=WeekResponse,
    summary="Get weekly calendar data",
    description="Returns 7 days of events for the current week (Monday to Sunday)",
)
async def get_week_data(
    db: Annotated[Session, Depends(get_db)],
    density: Annotated[
        Literal["compact", "standard"],
        Query(description="Display density mode"),
    ] = "standard",
) -> WeekResponse:
    """Get weekly calendar overview.

    Args:
        db: Database session.
        density: Display density - 'compact' shows 3-4 events, 'standard' shows 5-6.

    Returns:
        WeekResponse with 7 days of events.
    """
    now = datetime.now(timezone.utc)
    today_date = now.date()

    # Determine max events per day based on density
    max_events_per_day = 4 if density == "compact" else 6

    # Get week boundaries
    week_start, week_end = get_week_boundaries(now)

    # Fetch all events for the week
    events = (
        db.query(Event)
        .filter(
            Event.start_time >= week_start,
            Event.start_time <= week_end,
        )
        .order_by(Event.start_time)
        .all()
    )

    # Group events by date
    events_by_date: dict[str, list[Event]] = {}
    for event in events:
        date_key = event.start_time.date().isoformat()
        if date_key not in events_by_date:
            events_by_date[date_key] = []
        events_by_date[date_key].append(event)

    # Build day responses for each day of the week
    days = []
    current_date = week_start.date()
    for _ in range(7):
        date_key = current_date.isoformat()
        day_events = events_by_date.get(date_key, [])

        # Truncate event titles for compact display and limit count
        event_summaries = [
            EventSummary(
                id=e.id,
                title=e.title[:50] + "..." if len(e.title) > 50 else e.title,
                start_time=e.start_time,
                all_day=e.all_day,
            )
            for e in day_events[:max_events_per_day]
        ]

        days.append(
            DayEvents(
                date=date_key,
                is_today=current_date == today_date,
                events=event_summaries,
            )
        )

        current_date += timedelta(days=1)

    return WeekResponse(
        week_start=week_start.date().isoformat(),
        week_end=week_end.date().isoformat(),
        days=days,
        fetched_at=now,
    )
