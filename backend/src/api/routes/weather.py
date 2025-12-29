"""Weather API endpoint.

Provides current weather and 5-day forecast data from Open-Meteo API.
"""

from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.config import get_settings
from src.database import get_db
from src.schemas.weather import WeatherResponse
from src.services.weather_sync import WeatherSyncService

router = APIRouter(prefix="/weather", tags=["Dashboard Views"])


@router.get(
    "",
    response_model=WeatherResponse,
    summary="Get weather data",
    description="Returns current weather and 5-day forecast",
)
async def get_weather_data(
    db: Annotated[Session, Depends(get_db)],
) -> WeatherResponse:
    """Get weather data for the configured location.

    If no cached weather data exists or data is very stale (>2 hours),
    fetches fresh data from the Open-Meteo API.

    Args:
        db: Database session.

    Returns:
        WeatherResponse with current conditions and 5-day forecast.

    Raises:
        HTTPException: If weather data is unavailable.
    """
    settings = get_settings()
    service = WeatherSyncService(
        db,
        latitude=settings.weather.latitude,
        longitude=settings.weather.longitude,
    )

    # Get cached weather data
    weather_response = service.get_weather_response()

    if weather_response is None:
        # Try to fetch fresh data
        weather_data = service.sync_weather()
        if weather_data is None:
            raise HTTPException(
                status_code=503,
                detail="Weather data unavailable. Please try again later.",
            )
        weather_response = service.get_weather_response()

    # Check if data is too stale (>2 hours) and try to refresh
    if weather_response:
        fetched_at = datetime.fromisoformat(weather_response["fetched_at"])
        # Ensure timezone awareness (assume UTC if naive)
        if fetched_at.tzinfo is None:
            fetched_at = fetched_at.replace(tzinfo=timezone.utc)
        age_seconds = (datetime.now(timezone.utc) - fetched_at).total_seconds()

        if age_seconds > 7200:  # 2 hours
            # Try to refresh, but don't fail if it doesn't work
            service.sync_weather()
            weather_response = service.get_weather_response()

    if weather_response is None:
        raise HTTPException(
            status_code=503,
            detail="Weather data unavailable. Please try again later.",
        )

    # Ensure we have at least 5 forecast days (pad if necessary)
    forecast = weather_response.get("forecast", [])
    while len(forecast) < 5:
        forecast.append({
            "date": "",
            "temp_max": 0,
            "temp_min": 0,
            "condition": "unknown",
            "condition_text": "Unknown",
        })

    return WeatherResponse(
        current={
            "temperature": weather_response["current"]["temperature"],
            "condition": weather_response["current"]["condition"],
            "condition_text": weather_response["current"].get("condition_text"),
            "humidity": weather_response["current"].get("humidity"),
            "wind_speed": weather_response["current"].get("wind_speed"),
            "is_day": weather_response["current"].get("is_day", True),
        },
        forecast=forecast[:5],
        fetched_at=datetime.fromisoformat(weather_response["fetched_at"]),
    )
