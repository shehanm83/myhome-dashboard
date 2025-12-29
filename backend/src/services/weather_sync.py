"""Weather synchronization service using Open-Meteo API.

Fetches weather data from Open-Meteo API and stores it in the database.
Open-Meteo is free, no API key required, and provides excellent data.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import httpx
from sqlalchemy.orm import Session

from src.models.weather import WeatherData

logger = logging.getLogger(__name__)

# Open-Meteo API base URL
OPEN_METEO_API_URL = "https://api.open-meteo.com/v1/forecast"

# WMO Weather Condition Codes mapping
# See: https://open-meteo.com/en/docs#weathervariables
WMO_CONDITION_CODES: Dict[int, Dict[str, str]] = {
    0: {"code": "clear", "text": "Clear Sky"},
    1: {"code": "mainly_clear", "text": "Mainly Clear"},
    2: {"code": "partly_cloudy", "text": "Partly Cloudy"},
    3: {"code": "overcast", "text": "Overcast"},
    45: {"code": "fog", "text": "Fog"},
    48: {"code": "depositing_rime_fog", "text": "Depositing Rime Fog"},
    51: {"code": "drizzle_light", "text": "Light Drizzle"},
    53: {"code": "drizzle_moderate", "text": "Moderate Drizzle"},
    55: {"code": "drizzle_dense", "text": "Dense Drizzle"},
    56: {"code": "freezing_drizzle_light", "text": "Light Freezing Drizzle"},
    57: {"code": "freezing_drizzle_dense", "text": "Dense Freezing Drizzle"},
    61: {"code": "rain_slight", "text": "Slight Rain"},
    63: {"code": "rain_moderate", "text": "Moderate Rain"},
    65: {"code": "rain_heavy", "text": "Heavy Rain"},
    66: {"code": "freezing_rain_light", "text": "Light Freezing Rain"},
    67: {"code": "freezing_rain_heavy", "text": "Heavy Freezing Rain"},
    71: {"code": "snow_slight", "text": "Slight Snow"},
    73: {"code": "snow_moderate", "text": "Moderate Snow"},
    75: {"code": "snow_heavy", "text": "Heavy Snow"},
    77: {"code": "snow_grains", "text": "Snow Grains"},
    80: {"code": "rain_showers_slight", "text": "Slight Rain Showers"},
    81: {"code": "rain_showers_moderate", "text": "Moderate Rain Showers"},
    82: {"code": "rain_showers_violent", "text": "Violent Rain Showers"},
    85: {"code": "snow_showers_slight", "text": "Slight Snow Showers"},
    86: {"code": "snow_showers_heavy", "text": "Heavy Snow Showers"},
    95: {"code": "thunderstorm", "text": "Thunderstorm"},
    96: {"code": "thunderstorm_hail_slight", "text": "Thunderstorm with Slight Hail"},
    99: {"code": "thunderstorm_hail_heavy", "text": "Thunderstorm with Heavy Hail"},
}

# Simplified icon mapping for UI display
CONDITION_TO_ICON: Dict[str, str] = {
    "clear": "sunny",
    "mainly_clear": "sunny",
    "partly_cloudy": "partly_cloudy",
    "overcast": "cloudy",
    "fog": "fog",
    "depositing_rime_fog": "fog",
    "drizzle_light": "drizzle",
    "drizzle_moderate": "drizzle",
    "drizzle_dense": "rain",
    "freezing_drizzle_light": "sleet",
    "freezing_drizzle_dense": "sleet",
    "rain_slight": "rain",
    "rain_moderate": "rain",
    "rain_heavy": "rain_heavy",
    "freezing_rain_light": "sleet",
    "freezing_rain_heavy": "sleet",
    "snow_slight": "snow",
    "snow_moderate": "snow",
    "snow_heavy": "snow_heavy",
    "snow_grains": "snow",
    "rain_showers_slight": "rain_showers",
    "rain_showers_moderate": "rain_showers",
    "rain_showers_violent": "rain_heavy",
    "snow_showers_slight": "snow_showers",
    "snow_showers_heavy": "snow_heavy",
    "thunderstorm": "thunderstorm",
    "thunderstorm_hail_slight": "thunderstorm",
    "thunderstorm_hail_heavy": "thunderstorm",
}


def get_condition_from_code(wmo_code: int) -> Dict[str, str]:
    """Convert WMO weather code to condition info.

    Args:
        wmo_code: WMO weather condition code.

    Returns:
        Dictionary with 'code' and 'text' keys.
    """
    return WMO_CONDITION_CODES.get(
        wmo_code,
        {"code": "unknown", "text": "Unknown"},
    )


def get_icon_name(condition_code: str) -> str:
    """Get the icon name for a condition code.

    Args:
        condition_code: Weather condition code.

    Returns:
        Icon name for the condition.
    """
    return CONDITION_TO_ICON.get(condition_code, "unknown")


class WeatherSyncService:
    """Service for syncing weather data from Open-Meteo API.

    Provides methods to fetch current weather and forecast data
    and store it in the database.
    """

    def __init__(
        self,
        db: Session,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        timeout: float = 10.0,
    ):
        """Initialize the weather sync service.

        Args:
            db: Database session.
            latitude: Location latitude. Uses default if not specified.
            longitude: Location longitude. Uses default if not specified.
            timeout: HTTP request timeout in seconds.
        """
        self.db = db
        self.latitude = latitude
        self.longitude = longitude
        self.timeout = timeout
        self._client = httpx.Client(timeout=timeout)

    def _get_location(self) -> tuple[float, float]:
        """Get the weather location from config or database.

        Returns:
            Tuple of (latitude, longitude).
        """
        if self.latitude is not None and self.longitude is not None:
            return (self.latitude, self.longitude)

        # Try to get from database settings
        from src.models.settings import SystemSettings

        lat_setting = (
            self.db.query(SystemSettings)
            .filter(SystemSettings.key == "location_lat")
            .first()
        )
        lon_setting = (
            self.db.query(SystemSettings)
            .filter(SystemSettings.key == "location_lon")
            .first()
        )

        if lat_setting and lon_setting:
            try:
                return (float(lat_setting.value), float(lon_setting.value))
            except ValueError:
                pass

        # Default to London, UK if not configured
        logger.warning("Location not configured, using default (London, UK)")
        return (51.5074, -0.1278)

    def fetch_weather(self) -> Optional[Dict[str, Any]]:
        """Fetch weather data from Open-Meteo API.

        Returns:
            Weather data dictionary or None on error.
        """
        lat, lon = self._get_location()

        params = {
            "latitude": lat,
            "longitude": lon,
            "current": [
                "temperature_2m",
                "weather_code",
                "relative_humidity_2m",
                "wind_speed_10m",
                "is_day",
            ],
            "daily": [
                "weather_code",
                "temperature_2m_max",
                "temperature_2m_min",
            ],
            "forecast_days": 5,
            "timezone": "auto",
        }

        try:
            response = self._client.get(OPEN_METEO_API_URL, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch weather data: {e}")
            return None

    def sync_weather(self) -> Optional[WeatherData]:
        """Sync weather data from API and store in database.

        Returns:
            Updated WeatherData model or None on error.
        """
        data = self.fetch_weather()
        if data is None:
            return None

        lat, lon = self._get_location()

        try:
            # Parse current weather
            current = data.get("current", {})
            current_temp = current.get("temperature_2m")
            current_wmo_code = current.get("weather_code", 0)
            current_condition = get_condition_from_code(current_wmo_code)
            current_humidity = current.get("relative_humidity_2m")
            current_wind_speed = current.get("wind_speed_10m")
            is_day = current.get("is_day", 1) == 1  # Open-Meteo returns 1 for day, 0 for night

            # Parse daily forecast
            daily = data.get("daily", {})
            dates = daily.get("time", [])
            max_temps = daily.get("temperature_2m_max", [])
            min_temps = daily.get("temperature_2m_min", [])
            weather_codes = daily.get("weather_code", [])

            forecast_list = []
            for i in range(min(5, len(dates))):
                condition = get_condition_from_code(weather_codes[i] if i < len(weather_codes) else 0)
                forecast_list.append({
                    "date": dates[i],
                    "temp_max": max_temps[i] if i < len(max_temps) else None,
                    "temp_min": min_temps[i] if i < len(min_temps) else None,
                    "condition": condition["code"],
                    "condition_text": condition["text"],
                })

            # Find or create weather data record
            weather_data = (
                self.db.query(WeatherData)
                .filter(
                    WeatherData.location_lat == lat,
                    WeatherData.location_lon == lon,
                )
                .first()
            )

            if weather_data is None:
                weather_data = WeatherData(
                    location_lat=lat,
                    location_lon=lon,
                )
                self.db.add(weather_data)

            # Update weather data
            weather_data.current_temp = current_temp
            weather_data.current_condition = current_condition["code"]
            weather_data.current_humidity = current_humidity
            weather_data.current_wind_speed = current_wind_speed
            weather_data.is_day = is_day
            weather_data.forecast_json = json.dumps(forecast_list)
            weather_data.fetched_at = datetime.now(timezone.utc)

            self.db.commit()
            self.db.refresh(weather_data)

            logger.info(
                f"Weather synced: {current_temp}°C, {current_condition['text']}"
            )
            return weather_data

        except Exception as e:
            logger.exception(f"Failed to sync weather data: {e}")
            self.db.rollback()
            return None

    def get_latest_weather(self) -> Optional[WeatherData]:
        """Get the latest weather data from the database.

        Returns:
            Latest WeatherData or None if not found.
        """
        lat, lon = self._get_location()

        return (
            self.db.query(WeatherData)
            .filter(
                WeatherData.location_lat == lat,
                WeatherData.location_lon == lon,
            )
            .order_by(WeatherData.fetched_at.desc())
            .first()
        )

    def get_weather_response(self) -> Optional[Dict[str, Any]]:
        """Get formatted weather response for API.

        Returns:
            Weather response dictionary or None if no data.
        """
        weather = self.get_latest_weather()
        if weather is None:
            return None

        # Parse forecast from JSON
        forecast_list = []
        if weather.forecast_json:
            try:
                forecast_list = json.loads(weather.forecast_json)
            except json.JSONDecodeError:
                logger.error("Failed to parse forecast JSON")

        # Get condition text for current weather
        condition_info = None
        for code_info in WMO_CONDITION_CODES.values():
            if code_info["code"] == weather.current_condition:
                condition_info = code_info
                break

        return {
            "current": {
                "temperature": float(weather.current_temp) if weather.current_temp else 0,
                "condition": weather.current_condition or "unknown",
                "condition_text": condition_info["text"] if condition_info else "Unknown",
                "humidity": weather.current_humidity,
                "wind_speed": float(weather.current_wind_speed) if weather.current_wind_speed else None,
                "is_day": weather.is_day if weather.is_day is not None else True,
            },
            "forecast": forecast_list,
            "fetched_at": weather.fetched_at.isoformat(),
        }

    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()
