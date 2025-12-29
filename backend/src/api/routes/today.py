"""Today dashboard API endpoint.

Provides aggregated data for the Today View including:
- Today's calendar events
- Active reminders
- Current temperature reading
"""

from datetime import datetime, time
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.event import Event
from src.models.reminder import Reminder
from src.schemas.event import Event as EventSchema
from src.schemas.reminder import Reminder as ReminderSchema
from src.schemas.temperature import TemperatureReading as TemperatureSchema
from src.schemas.today import TodayResponse
from src.services.temperature import TemperatureService

router = APIRouter(prefix="/today", tags=["Dashboard Views"])


@router.get(
    "",
    response_model=TodayResponse,
    summary="Get today's dashboard data",
    description="Returns today's events, active reminders, and current temperature",
)
async def get_today_data(
    db: Annotated[Session, Depends(get_db)],
    density: Annotated[
        Literal["compact", "standard"],
        Query(description="Display density mode"),
    ] = "standard",
) -> TodayResponse:
    """Get aggregated data for the Today View.

    Args:
        db: Database session.
        density: Display density - 'compact' shows 3-4 items, 'standard' shows 5-6.

    Returns:
        TodayResponse with events, reminders, and temperature.
    """
    now = datetime.now()  # Use local time

    # Determine max items based on density
    max_items = 4 if density == "compact" else 6

    # Get today's date boundaries (local time, no timezone)
    today_start = datetime.combine(now.date(), time.min)
    today_end = datetime.combine(now.date(), time.max)

    # Fetch today's events
    events = (
        db.query(Event)
        .filter(
            Event.start_time >= today_start,
            Event.start_time <= today_end,
        )
        .order_by(Event.start_time)
        .limit(max_items)
        .all()
    )

    # Fetch active reminders (sorted by due date)
    reminders = (
        db.query(Reminder)
        .filter(Reminder.is_active == True)
        .order_by(Reminder.due_at)
        .limit(max_items)
        .all()
    )

    # Get latest temperature reading
    temp_service = TemperatureService(db, simulation_mode=True)
    latest_temp = temp_service.get_latest_reading()

    # Convert to response schemas
    event_schemas = [
        EventSchema(
            id=e.id,
            title=e.title,
            description=e.description,
            start_time=e.start_time,
            end_time=e.end_time,
            all_day=e.all_day,
            location=e.location,
            created_at=e.created_at,
            updated_at=e.updated_at,
        )
        for e in events
    ]

    reminder_schemas = [
        ReminderSchema(
            id=r.id,
            message=r.message,
            due_at=r.due_at,
            is_active=r.is_active,
        )
        for r in reminders
    ]

    temperature_schema = None
    if latest_temp:
        temperature_schema = TemperatureSchema(
            value_celsius=float(latest_temp.value_celsius),
            recorded_at=latest_temp.recorded_at,
            sensor_id=latest_temp.sensor_id,
        )

    return TodayResponse(
        events=event_schemas,
        reminders=reminder_schemas,
        temperature=temperature_schema,
        fetched_at=now,
    )
