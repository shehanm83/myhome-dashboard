"""Weather View screen with glassmorphism styling.

Shows current weather conditions and 5-day forecast with
SVG weather icons and temperature display in Celsius.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from src.components.current_weather import CurrentWeatherDisplay
from src.components.forecast_display import ForecastDisplay
from src.services.api_client import APIClient
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class WeatherView(BaseView):
    """Weather View screen with glassmorphism styling.

    Displays:
    - Current weather conditions (temperature, condition, humidity, wind)
    - 5-day weather forecast with daily temps and conditions

    Features:
    - Automatic periodic data refresh
    - SVG weather icons
    - Temperature display in Celsius
    - Theme-aware styling

    Signals:
        data_refreshed: Emitted when data is refreshed.
        stale_data_detected: Emitted when stale data is detected.
    """

    data_refreshed = Signal()
    stale_data_detected = Signal(str)

    # View configuration
    VIEW_NAME = "weather"
    SHOW_NAV_BAR = True

    # Refresh interval in milliseconds (30 minutes)
    REFRESH_INTERVAL_MS = 1800000

    # Staleness threshold (3x refresh interval = 90 minutes)
    STALE_THRESHOLD_MS = 5400000

    def __init__(
        self,
        api_client: Optional[APIClient] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the Weather View.

        Args:
            api_client: API client for backend communication. If None, creates one.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._api_client = api_client or APIClient()
        self._last_fetch_time: Optional[datetime] = None
        self._is_stale = False

        self._setup_ui()
        self._setup_refresh_timer()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the Weather View UI."""
        theme = ThemeManager.get_theme()

        # Header with title, location, and stale indicator
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        # Title and location container
        title_container = QVBoxLayout()
        title_container.setSpacing(2)

        title_label = QLabel("Weather")
        title_font = QFont("Segoe UI", 24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        title_container.addWidget(title_label)
        self._title_label = title_label

        # Location subtitle
        self._location_label = QLabel("Linköping, Sweden")
        location_font = QFont("Segoe UI", 12)
        self._location_label.setFont(location_font)
        self._location_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        title_container.addWidget(self._location_label)

        header_layout.addLayout(title_container)
        header_layout.addStretch()

        # Stale data indicator
        self._stale_indicator = QLabel()
        self._stale_indicator.setStyleSheet(
            f"color: {theme.accent_warning}; font-style: italic; background: transparent;"
        )
        stale_font = QFont()
        stale_font.setPointSize(10)
        self._stale_indicator.setFont(stale_font)
        self._stale_indicator.hide()
        header_layout.addWidget(self._stale_indicator)

        # Last updated time
        self._last_updated_label = QLabel()
        self._last_updated_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        updated_font = QFont()
        updated_font.setPointSize(10)
        self._last_updated_label.setFont(updated_font)
        header_layout.addWidget(self._last_updated_label)

        self.content_layout.addLayout(header_layout)

        # Separator
        self.content_layout.addWidget(self.create_separator())
        self.content_layout.addSpacing(12)

        # Main content area
        content_layout = QVBoxLayout()
        content_layout.setSpacing(16)

        # Current weather display
        self._current_weather = CurrentWeatherDisplay()
        content_layout.addWidget(self._current_weather, stretch=2)

        # 5-day forecast display
        self._forecast_display = ForecastDisplay()
        content_layout.addWidget(self._forecast_display, stretch=1)

        self.content_layout.addLayout(content_layout, stretch=1)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._title_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._location_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        self._stale_indicator.setStyleSheet(
            f"color: {theme.accent_warning}; font-style: italic; background: transparent;"
        )
        self._last_updated_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )

    def _setup_refresh_timer(self) -> None:
        """Set up the periodic refresh timer."""
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(self.REFRESH_INTERVAL_MS)
        self._refresh_timer.timeout.connect(self._refresh_data)

        # Staleness check timer (every 5 minutes)
        self._stale_check_timer = QTimer(self)
        self._stale_check_timer.setInterval(300000)
        self._stale_check_timer.timeout.connect(self._check_staleness)

    def on_activated(self) -> None:
        """Handle view activation."""
        logger.debug("WeatherView activated")
        self.set_nav_bar_current_view(self.VIEW_NAME)

        # Start refresh timer
        self._refresh_timer.start()
        self._stale_check_timer.start()

        # Refresh data immediately
        self._refresh_data()

    def on_deactivated(self) -> None:
        """Handle view deactivation."""
        logger.debug("WeatherView deactivated")

        # Stop refresh timer to save resources
        self._refresh_timer.stop()
        self._stale_check_timer.stop()

    def _refresh_data(self) -> None:
        """Refresh weather data from the backend."""
        logger.debug("Refreshing Weather View data")
        self._api_client.get_weather_async(
            on_success=self._on_data_received,
            on_error=self._on_data_error,
        )

    def _on_data_received(self, data: Dict[str, Any]) -> None:
        """Handle received data from the backend.

        Args:
            data: Weather response data.
        """
        logger.debug(f"Received Weather data: {data.get('current', {}).get('temperature')}°C")

        # Update current weather
        self._current_weather.set_weather(data.get("current"))

        # Update forecast
        self._forecast_display.set_forecast(data.get("forecast", []))

        # Update last fetch time
        self._last_fetch_time = datetime.now(timezone.utc)
        self._update_last_updated_label()

        # Clear stale state
        self._is_stale = False
        self._stale_indicator.hide()

        self.data_refreshed.emit()

    def _on_data_error(self, error: str) -> None:
        """Handle data fetch error.

        Args:
            error: Error message.
        """
        logger.error(f"Failed to fetch Weather data: {error}")
        self._check_staleness()

    def _check_staleness(self) -> None:
        """Check if data is stale and update indicator."""
        if self._last_fetch_time is None:
            return

        now = datetime.now(timezone.utc)
        age = now - self._last_fetch_time
        age_ms = age.total_seconds() * 1000

        was_stale = self._is_stale
        self._is_stale = age_ms > self.STALE_THRESHOLD_MS

        if self._is_stale:
            minutes = int(age.total_seconds() / 60)
            self._stale_indicator.setText(f"(Data {minutes}m old)")
            self._stale_indicator.show()

            if not was_stale:
                self.stale_data_detected.emit("weather")
        else:
            self._stale_indicator.hide()

        self._update_last_updated_label()

    def _update_last_updated_label(self) -> None:
        """Update the last updated time label."""
        if self._last_fetch_time is None:
            self._last_updated_label.setText("Never updated")
            return

        now = datetime.now(timezone.utc)
        age = now - self._last_fetch_time
        seconds = int(age.total_seconds())

        if seconds < 60:
            self._last_updated_label.setText("Updated just now")
        elif seconds < 3600:
            minutes = seconds // 60
            self._last_updated_label.setText(f"Updated {minutes}m ago")
        else:
            hours = seconds // 3600
            self._last_updated_label.setText(f"Updated {hours}h ago")

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        self._current_weather.set_compact(compact)
        self._forecast_display.set_compact(compact)

    @property
    def is_data_stale(self) -> bool:
        """Check if the data is stale."""
        return self._is_stale

    def force_refresh(self) -> None:
        """Force an immediate data refresh."""
        self._refresh_data()
