"""Health check endpoint.

Provides system health status and service availability information.
"""

from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.database import get_db
from src.schemas.base import HealthResponse

router = APIRouter(tags=["System"])


def check_database(db: Session) -> str:
    """Check database connectivity.

    Args:
        db: Database session.

    Returns:
        Status string: 'ok' or 'error'.
    """
    try:
        db.execute(text("SELECT 1"))
        return "ok"
    except Exception:
        return "error"


def check_google_calendar() -> str:
    """Check Google Calendar API status.

    Returns:
        Status string: 'ok', 'error', or 'not_configured'.
    """
    # TODO: Implement actual check when calendar service is available
    return "not_configured"


def check_weather_api() -> str:
    """Check Weather API status.

    Returns:
        Status string: 'ok' or 'error'.
    """
    # TODO: Implement actual check when weather service is available
    return "ok"


def check_temperature_sensor() -> str:
    """Check temperature sensor status.

    Returns:
        Status string: 'ok', 'error', or 'not_connected'.
    """
    # TODO: Implement actual check when temperature service is available
    return "not_connected"


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check endpoint",
    description="Returns backend service health status",
)
async def get_health(
    db: Annotated[Session, Depends(get_db)],
) -> HealthResponse:
    """Get system health status.

    Returns health information including database connectivity
    and external service status.
    """
    services = {
        "database": check_database(db),
        "google_calendar": check_google_calendar(),
        "weather_api": check_weather_api(),
        "temperature_sensor": check_temperature_sensor(),
    }

    # Determine overall status
    if services["database"] == "error":
        status = "unhealthy"
    elif any(v == "error" for v in services.values()):
        status = "degraded"
    else:
        status = "healthy"

    return HealthResponse(
        status=status,
        timestamp=datetime.now(timezone.utc),
        services=services,
    )
