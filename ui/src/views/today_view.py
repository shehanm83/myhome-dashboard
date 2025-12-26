"""Today View screen for displaying today's schedule and environment.

Shows today's calendar events, active reminders, and room temperature
with configurable display density and automatic refresh.
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from src.components.event_list import EventList
from src.components.reminder_list import ReminderList
from src.components.temperature_display import TemperatureDisplay
from src.services.api_client import APIClient
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class TodayView(BaseView):
    """Today View screen.

    Displays:
    - Today's calendar events
    - Active reminders
    - Current room temperature

    Features:
    - Configurable display density (compact/standard)
    - Automatic periodic data refresh
    - Stale data indicators (3x update interval threshold)

    Signals:
        data_refreshed: Emitted when data is refreshed.
        stale_data_detected: Emitted when stale data is detected.
    """

    data_refreshed = Signal()
    stale_data_detected = Signal(str)  # Data type that is stale

    # View configuration
    VIEW_NAME = "today"
    SHOW_NAV_BAR = True

    # Refresh interval in milliseconds (5 minutes)
    REFRESH_INTERVAL_MS = 300000

    # Staleness threshold (3x refresh interval)
    STALE_THRESHOLD_MS = 900000

    def __init__(
        self,
        api_client: Optional[APIClient] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the Today View.

        Args:
            api_client: API client for backend communication. If None, creates one.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._api_client = api_client or APIClient()
        self._display_density = "standard"
        self._compact = False
        self._last_fetch_time: Optional[datetime] = None
        self._is_stale = False

        self._setup_ui()
        self._setup_refresh_timer()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the Today View UI."""
        theme = ThemeManager.get_theme()

        # Header with title and stale indicator
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        self._title_label = QLabel("Today")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        header_layout.addWidget(self._title_label)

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
        self.content_layout.addSpacing(8)

        # Main content area - horizontal split
        content_split = QHBoxLayout()
        content_split.setSpacing(16)

        # Left column: Events and Reminders
        left_column = QVBoxLayout()
        left_column.setSpacing(16)

        # Events list
        self._event_list = EventList(compact=self._compact)
        left_column.addWidget(self._event_list, stretch=2)

        # Reminders list
        self._reminder_list = ReminderList(compact=self._compact)
        left_column.addWidget(self._reminder_list, stretch=1)

        content_split.addLayout(left_column, stretch=2)

        # Right column: Temperature
        right_column = QVBoxLayout()
        right_column.setSpacing(16)

        self._temperature_display = TemperatureDisplay(compact=self._compact)
        self._temperature_display.stale_state_changed.connect(
            self._on_temperature_stale_changed
        )
        right_column.addWidget(self._temperature_display)
        right_column.addStretch()

        content_split.addLayout(right_column, stretch=1)

        self.content_layout.addLayout(content_split, stretch=1)

    def _setup_refresh_timer(self) -> None:
        """Set up the periodic refresh timer."""
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(self.REFRESH_INTERVAL_MS)
        self._refresh_timer.timeout.connect(self._refresh_data)

        # Staleness check timer (every minute)
        self._stale_check_timer = QTimer(self)
        self._stale_check_timer.setInterval(60000)
        self._stale_check_timer.timeout.connect(self._check_staleness)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._title_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._stale_indicator.setStyleSheet(
            f"color: {theme.accent_warning}; font-style: italic; background: transparent;"
        )
        self._last_updated_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )

    def on_activated(self) -> None:
        """Handle view activation."""
        logger.debug("TodayView activated")
        self.set_nav_bar_current_view(self.VIEW_NAME)

        # Start refresh timer
        self._refresh_timer.start()
        self._stale_check_timer.start()

        # Refresh data immediately
        self._refresh_data()

    def on_deactivated(self) -> None:
        """Handle view deactivation."""
        logger.debug("TodayView deactivated")

        # Stop refresh timer to save resources
        self._refresh_timer.stop()
        self._stale_check_timer.stop()

    def _refresh_data(self) -> None:
        """Refresh all data from the backend."""
        logger.debug("Refreshing Today View data")
        self._api_client.get_today_async(
            density=self._display_density,
            on_success=self._on_data_received,
            on_error=self._on_data_error,
        )

    def _on_data_received(self, data: Dict[str, Any]) -> None:
        """Handle received data from the backend.

        Args:
            data: Today response data.
        """
        logger.debug(f"Received Today data: {len(data.get('events', []))} events, "
                    f"{len(data.get('reminders', []))} reminders")

        # Update components
        self._event_list.set_events(data.get("events", []))
        self._reminder_list.set_reminders(data.get("reminders", []))
        self._temperature_display.set_temperature(data.get("temperature"))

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
        logger.error(f"Failed to fetch Today data: {error}")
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
                self.stale_data_detected.emit("today")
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

    def _on_temperature_stale_changed(self, is_stale: bool) -> None:
        """Handle temperature staleness change.

        Args:
            is_stale: Whether temperature is stale.
        """
        if is_stale:
            self.stale_data_detected.emit("temperature")

    def set_display_density(self, density: str) -> None:
        """Set the display density mode.

        Args:
            density: Display density - 'compact' or 'standard'.
        """
        if density not in ("compact", "standard"):
            logger.warning(f"Invalid display density: {density}")
            return

        self._display_density = density
        self._compact = density == "compact"

        # Update components
        self._event_list.set_compact(self._compact)
        self._reminder_list.set_compact(self._compact)
        self._temperature_display.set_compact(self._compact)

        # Refresh data with new density
        self._refresh_data()

    @property
    def display_density(self) -> str:
        """Get current display density."""
        return self._display_density

    @property
    def is_data_stale(self) -> bool:
        """Check if the data is stale."""
        return self._is_stale

    def force_refresh(self) -> None:
        """Force an immediate data refresh."""
        self._refresh_data()
