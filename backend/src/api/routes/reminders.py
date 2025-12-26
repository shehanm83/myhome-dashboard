"""Reminders API endpoints.

Provides CRUD operations for user reminders.
"""

from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.reminder import Reminder
from src.schemas.reminder import (
    CreateReminderRequest,
    Reminder as ReminderSchema,
    RemindersResponse,
)

router = APIRouter(prefix="/reminders", tags=["Reminders"])


@router.get(
    "",
    response_model=RemindersResponse,
    summary="Get active reminders",
    description="Returns all active (not dismissed) reminders",
)
async def get_reminders(
    db: Annotated[Session, Depends(get_db)],
) -> RemindersResponse:
    """Get all active reminders.

    Returns reminders that have not been dismissed, sorted by due date.

    Args:
        db: Database session.

    Returns:
        RemindersResponse with list of active reminders.
    """
    reminders = (
        db.query(Reminder)
        .filter(Reminder.is_active == True)
        .order_by(Reminder.due_at)
        .all()
    )

    return RemindersResponse(
        reminders=[
            ReminderSchema(
                id=r.id,
                message=r.message,
                due_at=r.due_at,
                is_active=r.is_active,
            )
            for r in reminders
        ]
    )


@router.post(
    "",
    response_model=ReminderSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a reminder",
    description="Creates a new reminder with the given message and due date",
)
async def create_reminder(
    request: CreateReminderRequest,
    db: Annotated[Session, Depends(get_db)],
) -> ReminderSchema:
    """Create a new reminder.

    Args:
        request: CreateReminderRequest with message and due_at.
        db: Database session.

    Returns:
        The created Reminder.

    Raises:
        HTTPException: If validation fails.
    """
    reminder = Reminder(
        message=request.message,
        due_at=request.due_at,
        is_active=True,
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    return ReminderSchema(
        id=reminder.id,
        message=reminder.message,
        due_at=reminder.due_at,
        is_active=reminder.is_active,
    )


@router.post(
    "/{reminder_id}/dismiss",
    response_model=ReminderSchema,
    summary="Dismiss a reminder",
    description="Marks a reminder as dismissed (inactive)",
)
async def dismiss_reminder(
    reminder_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> ReminderSchema:
    """Dismiss a reminder.

    Sets is_active to False for the specified reminder.

    Args:
        reminder_id: UUID of the reminder to dismiss.
        db: Database session.

    Returns:
        The updated Reminder.

    Raises:
        HTTPException: If reminder not found.
    """
    reminder = db.query(Reminder).filter_by(id=reminder_id).first()

    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "not_found", "message": "Reminder not found"},
        )

    reminder.is_active = False
    reminder.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(reminder)

    return ReminderSchema(
        id=reminder.id,
        message=reminder.message,
        due_at=reminder.due_at,
        is_active=reminder.is_active,
    )


@router.delete(
    "/{reminder_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a reminder",
    description="Permanently deletes a reminder",
)
async def delete_reminder(
    reminder_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Delete a reminder.

    Permanently removes the reminder from the database.

    Args:
        reminder_id: UUID of the reminder to delete.
        db: Database session.

    Raises:
        HTTPException: If reminder not found.
    """
    reminder = db.query(Reminder).filter_by(id=reminder_id).first()

    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "not_found", "message": "Reminder not found"},
        )

    db.delete(reminder)
    db.commit()
