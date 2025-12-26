"""Temperature API endpoint.

Provides current room temperature readings from sensors.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database import get_db
from src.schemas.temperature import TemperatureReading, TemperatureResponse
from src.services.temperature import TemperatureService

router = APIRouter(prefix="/temperature", tags=["Sensors"])


@router.get(
    "",
    response_model=TemperatureResponse,
    summary="Get current room temperature",
    description="Returns the latest temperature reading from the sensor",
)
async def get_temperature(
    db: Annotated[Session, Depends(get_db)],
) -> TemperatureResponse:
    """Get the current room temperature.

    Returns the most recent temperature reading from the database.
    If no readings are available, returns a response with null reading.

    Args:
        db: Database session.

    Returns:
        TemperatureResponse with the latest reading.
    """
    temp_service = TemperatureService(db, simulation_mode=True)
    latest = temp_service.get_latest_reading()

    if latest:
        reading = TemperatureReading(
            value_celsius=float(latest.value_celsius),
            recorded_at=latest.recorded_at,
            sensor_id=latest.sensor_id,
        )
        return TemperatureResponse(reading=reading)

    return TemperatureResponse(reading=None)
