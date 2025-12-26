"""PIR sensor presence detection service.

Provides presence detection for power management with graceful
degradation when the sensor is unavailable or fails.
"""

import logging
from typing import Optional

from PySide6.QtCore import QObject, QTimer, Signal

logger = logging.getLogger(__name__)


class PresenceService(QObject):
    """PIR motion sensor presence detection service.

    Detects presence using a PIR sensor (e.g., HC-SR501) connected via GPIO.
    Implements graceful degradation when sensor is unavailable or fails.

    Signals:
        presence_detected: Emitted when motion is detected.
        presence_lost: Emitted after timeout with no motion.
        sensor_status_changed: Emitted when sensor availability changes.
    """

    presence_detected = Signal()
    presence_lost = Signal()
    sensor_status_changed = Signal(bool)  # is_available

    # Default timeout before presence is considered lost (seconds)
    DEFAULT_TIMEOUT_SECONDS = 30

    # Sensor check interval (seconds)
    SENSOR_CHECK_INTERVAL = 60

    def __init__(
        self,
        gpio_pin: int = 17,
        timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
        parent: Optional[QObject] = None,
    ) -> None:
        """Initialize the presence service.

        Args:
            gpio_pin: GPIO pin number for PIR sensor.
            timeout_seconds: Seconds before presence_lost is emitted.
            parent: Parent QObject.
        """
        super().__init__(parent)

        self._gpio_pin = gpio_pin
        self._timeout_seconds = timeout_seconds
        self._is_present = False
        self._sensor_available = False
        self._pir_sensor = None
        self._degraded_mode = False

        # Presence timeout timer
        self._timeout_timer = QTimer(self)
        self._timeout_timer.timeout.connect(self._on_presence_timeout)
        self._timeout_timer.setSingleShot(True)

        # Sensor health check timer
        self._health_timer = QTimer(self)
        self._health_timer.timeout.connect(self._check_sensor_health)

        # Try to initialize sensor
        self._init_sensor()

    def _init_sensor(self) -> None:
        """Initialize the PIR sensor with graceful fallback."""
        try:
            from gpiozero import MotionSensor
            from gpiozero.exc import BadPinFactory

            try:
                self._pir_sensor = MotionSensor(
                    self._gpio_pin,
                    queue_len=5,
                    sample_rate=10,
                    threshold=0.6,
                )
                self._pir_sensor.when_motion = self._on_motion
                self._pir_sensor.when_no_motion = self._on_no_motion
                self._sensor_available = True
                self._degraded_mode = False
                logger.info(f"PIR sensor initialized on GPIO {self._gpio_pin}")
            except BadPinFactory as e:
                logger.warning(f"GPIO not available: {e}")
                self._enter_degraded_mode("GPIO factory unavailable")

        except ImportError:
            logger.warning("gpiozero not installed, entering degraded mode")
            self._enter_degraded_mode("gpiozero not installed")
        except Exception as e:
            logger.error(f"Failed to initialize PIR sensor: {e}")
            self._enter_degraded_mode(f"Initialization error: {e}")

    def _enter_degraded_mode(self, reason: str) -> None:
        """Enter degraded mode (no sensor available).

        In degraded mode, presence is always assumed (screen stays bright).

        Args:
            reason: Reason for entering degraded mode.
        """
        self._degraded_mode = True
        self._sensor_available = False
        self._is_present = True  # Default to present (screen stays active)
        self.sensor_status_changed.emit(False)
        logger.warning(f"Presence service in degraded mode: {reason}")

    def _exit_degraded_mode(self) -> None:
        """Exit degraded mode after sensor recovery."""
        if self._degraded_mode:
            self._degraded_mode = False
            self._sensor_available = True
            self.sensor_status_changed.emit(True)
            logger.info("Presence service recovered from degraded mode")

    def _on_motion(self) -> None:
        """Handle motion detection from PIR sensor."""
        self._timeout_timer.stop()

        if not self._is_present:
            self._is_present = True
            self.presence_detected.emit()
            logger.debug("Motion detected - presence")

        # Reset timeout
        self._timeout_timer.start(self._timeout_seconds * 1000)

    def _on_no_motion(self) -> None:
        """Handle no motion from PIR sensor."""
        # Start timeout if not already running
        if not self._timeout_timer.isActive() and self._is_present:
            self._timeout_timer.start(self._timeout_seconds * 1000)
            logger.debug("No motion - starting timeout")

    def _on_presence_timeout(self) -> None:
        """Handle presence timeout."""
        if self._is_present:
            self._is_present = False
            self.presence_lost.emit()
            logger.debug("Presence timeout - no presence")

    def _check_sensor_health(self) -> None:
        """Check if the sensor is still working."""
        if self._pir_sensor is None and not self._degraded_mode:
            # Try to reinitialize
            self._init_sensor()
            return

        if self._pir_sensor:
            try:
                # Try to read sensor value as health check
                _ = self._pir_sensor.value
                if not self._sensor_available:
                    self._exit_degraded_mode()
            except Exception as e:
                logger.warning(f"Sensor health check failed: {e}")
                if self._sensor_available:
                    self._enter_degraded_mode(f"Health check failed: {e}")

    def start(self) -> None:
        """Start presence detection."""
        self._health_timer.start(self.SENSOR_CHECK_INTERVAL * 1000)

        if self._sensor_available:
            # Initial motion check
            if self._pir_sensor and self._pir_sensor.motion_detected:
                self._on_motion()
            else:
                self._timeout_timer.start(self._timeout_seconds * 1000)
            logger.info("Presence detection started")
        else:
            # In degraded mode, assume presence
            self._is_present = True
            logger.info("Presence detection started (degraded mode - assuming presence)")

    def stop(self) -> None:
        """Stop presence detection."""
        self._timeout_timer.stop()
        self._health_timer.stop()
        logger.info("Presence detection stopped")

    def simulate_motion(self) -> None:
        """Simulate motion detection (for testing/manual override).

        Can be used to keep the display active without actual motion.
        """
        self._on_motion()
        logger.debug("Simulated motion")

    @property
    def is_present(self) -> bool:
        """Check if presence is currently detected."""
        return self._is_present

    @property
    def is_sensor_available(self) -> bool:
        """Check if the PIR sensor is available."""
        return self._sensor_available

    @property
    def is_degraded(self) -> bool:
        """Check if operating in degraded mode."""
        return self._degraded_mode

    @property
    def timeout_seconds(self) -> int:
        """Get the presence timeout in seconds."""
        return self._timeout_seconds

    def set_timeout(self, seconds: int) -> None:
        """Set the presence timeout.

        Args:
            seconds: New timeout in seconds.
        """
        self._timeout_seconds = seconds

        # Restart timer with new value if running
        if self._timeout_timer.isActive():
            self._timeout_timer.stop()
            self._timeout_timer.start(seconds * 1000)
