"""Temperature sensor reading service.

Implements temperature reading from various sensor types.
Currently supports simulation mode and file-based sensor (for DHT22 via pigpio).
"""

import logging
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Optional

from sqlalchemy.orm import Session

from src.models.temperature import TemperatureReading

logger = logging.getLogger(__name__)

# Common sensor paths for Raspberry Pi
DHT_SENSOR_PATH = Path("/sys/devices/platform/dht11@0/iio:device0/in_temp_input")
DS18B20_BASE_PATH = Path("/sys/bus/w1/devices")


class TemperatureServiceError(Exception):
    """Exception raised when temperature reading fails."""

    pass


class TemperatureService:
    """Service for reading room temperature from sensors.

    Supports multiple sensor types:
    - Simulation mode (for development/testing)
    - DHT11/DHT22 via kernel driver
    - DS18B20 1-Wire sensor

    Falls back gracefully if sensor is not available.
    """

    def __init__(
        self,
        db: Session,
        sensor_id: str = "room1",
        simulation_mode: bool = False,
    ):
        """Initialize the temperature service.

        Args:
            db: Database session.
            sensor_id: Identifier for this sensor.
            simulation_mode: If True, generate simulated readings.
        """
        self.db = db
        self.sensor_id = sensor_id
        self.simulation_mode = simulation_mode
        self._last_reading: Optional[Decimal] = None
        self._sensor_path: Optional[Path] = None

        # Detect available sensor
        if not simulation_mode:
            self._detect_sensor()

    def _detect_sensor(self) -> None:
        """Detect available temperature sensor."""
        # Check for DHT sensor
        if DHT_SENSOR_PATH.exists():
            self._sensor_path = DHT_SENSOR_PATH
            logger.info(f"Detected DHT sensor at {DHT_SENSOR_PATH}")
            return

        # Check for DS18B20 1-Wire sensor
        if DS18B20_BASE_PATH.exists():
            for device_dir in DS18B20_BASE_PATH.iterdir():
                if device_dir.name.startswith("28-"):
                    slave_file = device_dir / "w1_slave"
                    if slave_file.exists():
                        self._sensor_path = slave_file
                        logger.info(f"Detected DS18B20 sensor at {slave_file}")
                        return

        logger.warning(
            "No temperature sensor detected, readings will fail or use fallback"
        )

    @property
    def is_available(self) -> bool:
        """Check if temperature sensor is available."""
        return self.simulation_mode or self._sensor_path is not None

    def read_temperature(self) -> Optional[Decimal]:
        """Read current temperature from sensor.

        Returns:
            Temperature in Celsius as Decimal, or None if reading fails.
        """
        if self.simulation_mode:
            return self._simulate_reading()

        if not self._sensor_path:
            logger.warning("No sensor path configured")
            return None

        try:
            return self._read_from_sensor()
        except Exception as e:
            logger.error(f"Failed to read temperature: {e}")
            return None

    def _simulate_reading(self) -> Decimal:
        """Generate a simulated temperature reading.

        Produces realistic values around 21°C with small variations.

        Returns:
            Simulated temperature in Celsius.
        """
        base_temp = 21.0

        # Add time-of-day variation (warmer during day)
        hour = datetime.now().hour
        if 6 <= hour < 18:
            base_temp += 1.5
        else:
            base_temp -= 0.5

        # Add small random variation
        variation = random.uniform(-0.5, 0.5)

        # Add drift from last reading for continuity
        if self._last_reading:
            drift = float(self._last_reading) - base_temp
            # Slowly return to base temperature
            drift *= 0.9
            base_temp += drift

        temp = round(base_temp + variation, 2)
        self._last_reading = Decimal(str(temp))
        return self._last_reading

    def _read_from_sensor(self) -> Optional[Decimal]:
        """Read temperature from physical sensor.

        Returns:
            Temperature in Celsius as Decimal, or None if reading fails.
        """
        if not self._sensor_path or not self._sensor_path.exists():
            return None

        try:
            content = self._sensor_path.read_text().strip()

            # DHT sensor format: raw millidegrees
            if "dht" in str(self._sensor_path).lower():
                temp_millidegrees = int(content)
                temp = Decimal(temp_millidegrees) / 1000
                return temp.quantize(Decimal("0.01"))

            # DS18B20 format: two lines, second contains t=<millidegrees>
            if "w1_slave" in str(self._sensor_path):
                lines = content.split("\n")
                if len(lines) >= 2 and "YES" in lines[0]:
                    temp_str = lines[1].split("t=")[1]
                    temp_millidegrees = int(temp_str)
                    temp = Decimal(temp_millidegrees) / 1000
                    return temp.quantize(Decimal("0.01"))

            logger.warning(f"Unknown sensor format at {self._sensor_path}")
            return None

        except (ValueError, IndexError, IOError) as e:
            logger.error(f"Failed to parse sensor data: {e}")
            return None

    def record_reading(self) -> Optional[TemperatureReading]:
        """Read temperature and save to database.

        Returns:
            The created TemperatureReading model, or None if reading fails.
        """
        temp = self.read_temperature()
        if temp is None:
            return None

        reading = TemperatureReading(
            value_celsius=temp,
            sensor_id=self.sensor_id,
        )
        self.db.add(reading)
        self.db.commit()

        logger.debug(f"Recorded temperature: {temp}°C from sensor {self.sensor_id}")
        return reading

    def get_latest_reading(self) -> Optional[TemperatureReading]:
        """Get the most recent temperature reading from the database.

        Returns:
            Latest TemperatureReading or None if no readings exist.
        """
        return (
            self.db.query(TemperatureReading)
            .filter_by(sensor_id=self.sensor_id)
            .order_by(TemperatureReading.recorded_at.desc())
            .first()
        )

    def get_readings_since(
        self, since: datetime, limit: int = 100
    ) -> list[TemperatureReading]:
        """Get temperature readings since a specific time.

        Args:
            since: Start time for readings.
            limit: Maximum number of readings to return.

        Returns:
            List of TemperatureReading models ordered by time (oldest first).
        """
        return (
            self.db.query(TemperatureReading)
            .filter(
                TemperatureReading.sensor_id == self.sensor_id,
                TemperatureReading.recorded_at >= since,
            )
            .order_by(TemperatureReading.recorded_at.asc())
            .limit(limit)
            .all()
        )

    def cleanup_old_readings(self, retain_hours: int = 24) -> int:
        """Delete temperature readings older than specified hours.

        Args:
            retain_hours: Number of hours of readings to retain.

        Returns:
            Number of readings deleted.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(hours=retain_hours)
        deleted = (
            self.db.query(TemperatureReading)
            .filter(TemperatureReading.recorded_at < cutoff)
            .delete()
        )
        self.db.commit()
        logger.info(f"Cleaned up {deleted} old temperature readings")
        return deleted
