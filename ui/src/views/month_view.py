"""Month View screen for displaying monthly calendar.

Shows a monthly calendar grid with event indicators (dots)
for days that have events.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QWidget,
)

from src.components.month_grid import MonthGrid
from src.services.api_client import APIClient
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class MonthView(BaseView):
    """Month View screen.

    Displays:
    - Monthly calendar grid
    - Event indicator dots for days with events
    - Today highlight indicator
    - Month/Year navigation

    Features:
    - Fits on screen without scrolling
    - Automatic periodic data refresh
    - Stale data indicators

    Signals:
        data_refreshed: Emitted when data is refreshed.
        stale_data_detected: Emitted when stale data is detected.
    """

    data_refreshed = Signal()
    stale_data_detected = Signal(str)

    # View configuration
    VIEW_NAME = "month"
    SHOW_NAV_BAR = True

    # Refresh interval in milliseconds (15 minutes)
    REFRESH_INTERVAL_MS = 900000

    # Staleness threshold (3x refresh interval)
    STALE_THRESHOLD_MS = 2700000

    def __init__(
        self,
        api_client: Optional[APIClient] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the Month View.

        Args:
            api_client: API client for backend communication. If None, creates one.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._api_client = api_client or APIClient()
        self._last_fetch_time: Optional[datetime] = None
        self._is_stale = False
        self._current_year: Optional[int] = None
        self._current_month: Optional[int] = None
        self._month_name = ""

        self._setup_ui()
        self._setup_refresh_timer()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the Month View UI."""
        theme = ThemeManager.get_theme()

        # Header with title and month/year
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        self._title_label = QLabel("Monthly Calendar")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        header_layout.addWidget(self._title_label)

        # Month/Year label
        self._month_year_label = QLabel()
        month_font = QFont()
        month_font.setPointSize(16)
        self._month_year_label.setFont(month_font)
        self._month_year_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        header_layout.addWidget(self._month_year_label)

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

        # Month grid - takes most of the space
        self._month_grid = MonthGrid()
        self._month_grid.day_clicked.connect(self._on_day_clicked)
        self.content_layout.addWidget(self._month_grid, stretch=1)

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
        self._month_year_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        self._stale_indicator.setStyleSheet(
            f"color: {theme.accent_warning}; font-style: italic; background: transparent;"
        )
        self._last_updated_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )

    def on_activated(self) -> None:
        """Handle view activation."""
        logger.debug("MonthView activated")
        self.set_nav_bar_current_view(self.VIEW_NAME)

        # Start refresh timer
        self._refresh_timer.start()
        self._stale_check_timer.start()

        # Refresh data immediately
        self._refresh_data()

    def on_deactivated(self) -> None:
        """Handle view deactivation."""
        logger.debug("MonthView deactivated")

        # Stop refresh timer to save resources
        self._refresh_timer.stop()
        self._stale_check_timer.stop()

    def _refresh_data(self) -> None:
        """Refresh month data from the backend."""
        logger.debug("Refreshing Month View data")
        self._api_client.get_month_async(
            year=self._current_year,
            month=self._current_month,
            on_success=self._on_data_received,
            on_error=self._on_data_error,
        )

    def _on_data_received(self, data: Dict[str, Any]) -> None:
        """Handle received data from the backend.

        Args:
            data: Month response data.
        """
        weeks = data.get("weeks", [])
        logger.debug(f"Received Month data: {len(weeks)} weeks")

        # Update month/year info
        self._current_year = data.get("year")
        self._current_month = data.get("month")
        self._month_name = data.get("month_name", "")
        self._update_month_year_label()

        # Update grid
        self._month_grid.set_month_data(weeks)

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
        logger.error(f"Failed to fetch Month data: {error}")
        self._check_staleness()

    def _update_month_year_label(self) -> None:
        """Update the month/year label."""
        if self._month_name and self._current_year:
            self._month_year_label.setText(f"{self._month_name} {self._current_year}")
        else:
            self._month_year_label.setText("")

    def _on_day_clicked(self, date: str) -> None:
        """Handle day cell click.

        Args:
            date: Date string that was clicked.
        """
        logger.debug(f"Day clicked: {date}")
        # Could navigate to day detail view or week view in future
        self.user_activity.emit()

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
                self.stale_data_detected.emit("month")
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

    def set_month(self, year: int, month: int) -> None:
        """Set the month to display.

        Args:
            year: Year to display.
            month: Month to display (1-12).
        """
        if month < 1 or month > 12:
            logger.warning(f"Invalid month: {month}")
            return

        self._current_year = year
        self._current_month = month
        self._refresh_data()

    def go_to_current_month(self) -> None:
        """Navigate to the current month."""
        now = datetime.now()
        self.set_month(now.year, now.month)

    @property
    def current_year(self) -> Optional[int]:
        """Get current displayed year."""
        return self._current_year

    @property
    def current_month(self) -> Optional[int]:
        """Get current displayed month."""
        return self._current_month

    @property
    def is_data_stale(self) -> bool:
        """Check if the data is stale."""
        return self._is_stale

    def force_refresh(self) -> None:
        """Force an immediate data refresh."""
        self._refresh_data()
