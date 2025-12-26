# Pydantic schemas

from src.schemas.base import (
    ErrorResponse,
    HealthResponse,
    SettingsResponse,
    UpdateSettingsRequest,
)
from src.schemas.event import DayEvents, Event, EventBase, EventSummary
from src.schemas.reminder import (
    CreateReminderRequest,
    Reminder,
    ReminderBase,
    RemindersResponse,
)
from src.schemas.temperature import TemperatureReading, TemperatureResponse
from src.schemas.today import TodayResponse

__all__ = [
    # Base
    "ErrorResponse",
    "HealthResponse",
    "SettingsResponse",
    "UpdateSettingsRequest",
    # Event
    "DayEvents",
    "Event",
    "EventBase",
    "EventSummary",
    # Reminder
    "CreateReminderRequest",
    "Reminder",
    "ReminderBase",
    "RemindersResponse",
    # Temperature
    "TemperatureReading",
    "TemperatureResponse",
    # Today
    "TodayResponse",
]
