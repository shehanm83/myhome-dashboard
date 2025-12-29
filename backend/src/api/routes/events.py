"""Events CRUD API endpoints.

Provides endpoints for managing calendar events:
- GET /api/events - List all events
- POST /api/events - Create a new event
- GET /api/events/{id} - Get a specific event
- PUT /api/events/{id} - Update an event
- DELETE /api/events/{id} - Delete an event
"""

from datetime import datetime, timedelta, timezone
from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.event import Event
from src.schemas.base import MessageResponse
from src.schemas.event import Event as EventSchema
from src.schemas.event import EventCreate, EventUpdate

router = APIRouter(prefix="/events", tags=["Events"])


@router.get(
    "",
    response_model=list[EventSchema],
    summary="List all events",
    description="Returns a list of events, optionally filtered by date range",
)
async def list_events(
    db: Annotated[Session, Depends(get_db)],
    start_date: Annotated[
        Optional[datetime],
        Query(description="Filter events starting from this date (UTC)"),
    ] = None,
    end_date: Annotated[
        Optional[datetime],
        Query(description="Filter events ending before this date (UTC)"),
    ] = None,
    limit: Annotated[
        int,
        Query(ge=1, le=100, description="Maximum number of events to return"),
    ] = 50,
) -> list[EventSchema]:
    """List all events with optional date filtering.

    Args:
        db: Database session.
        start_date: Optional start date filter (inclusive).
        end_date: Optional end date filter (exclusive).
        limit: Maximum number of events to return.

    Returns:
        List of events matching the filters.
    """
    query = db.query(Event)

    # Apply date filters
    if start_date:
        query = query.filter(Event.end_time >= start_date)
    if end_date:
        query = query.filter(Event.start_time < end_date)

    # Order by start time and limit
    events = query.order_by(Event.start_time).limit(limit).all()

    return [EventSchema.model_validate(e) for e in events]


@router.post(
    "",
    response_model=EventSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new event",
    description="Creates a new calendar event",
)
async def create_event(
    event_data: EventCreate,
    db: Annotated[Session, Depends(get_db)],
) -> EventSchema:
    """Create a new calendar event.

    Args:
        event_data: Event data to create.
        db: Database session.

    Returns:
        Created event.
    """
    # Create new event
    event = Event(
        title=event_data.title,
        description=event_data.description,
        start_time=event_data.start_time,
        end_time=event_data.end_time,
        all_day=event_data.all_day,
        location=event_data.location,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return EventSchema.model_validate(event)


@router.get(
    "/{event_id}",
    response_model=EventSchema,
    summary="Get an event",
    description="Returns a specific event by ID",
)
async def get_event(
    event_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> EventSchema:
    """Get a specific event by ID.

    Args:
        event_id: Event UUID.
        db: Database session.

    Returns:
        The requested event.

    Raises:
        HTTPException: If event not found.
    """
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with id '{event_id}' not found",
        )

    return EventSchema.model_validate(event)


@router.put(
    "/{event_id}",
    response_model=EventSchema,
    summary="Update an event",
    description="Updates an existing event (partial update supported)",
)
async def update_event(
    event_id: str,
    event_data: EventUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> EventSchema:
    """Update an existing event.

    Args:
        event_id: Event UUID.
        event_data: Event data to update (partial update supported).
        db: Database session.

    Returns:
        Updated event.

    Raises:
        HTTPException: If event not found.
    """
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with id '{event_id}' not found",
        )

    # Update only provided fields
    update_data = event_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)

    # Validate end_time >= start_time
    if event.end_time < event.start_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_time must be greater than or equal to start_time",
        )

    db.commit()
    db.refresh(event)

    return EventSchema.model_validate(event)


@router.delete(
    "/{event_id}",
    response_model=MessageResponse,
    summary="Delete an event",
    description="Deletes an event by ID",
)
async def delete_event(
    event_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> MessageResponse:
    """Delete an event by ID.

    Args:
        event_id: Event UUID.
        db: Database session.

    Returns:
        Success message.

    Raises:
        HTTPException: If event not found.
    """
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with id '{event_id}' not found",
        )

    db.delete(event)
    db.commit()

    return MessageResponse(message=f"Event '{event.title}' deleted successfully")
