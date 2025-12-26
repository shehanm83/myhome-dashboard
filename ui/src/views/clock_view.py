"""Full-screen clock view with glassmorphism theme.

Default boot view showing digital clock with date,
using a clean, minimal design aesthetic.
"""

import logging
from typing import Optional

from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QWidget

from src.components.clock_widget import ClockWidget
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class ClockView(BaseView):
    """Full-screen clock display view with modern design.

    Shows a large digital clock with date in a clean,
    themed interface with glassmorphism effects.

    Features:
        - 1-second update interval for accurate time display
        - Touch anywhere to navigate to the weekly calendar
        - Theme-aware styling (light/dark modes)
        - Resource-efficient (timer pauses when view inactive)
        - No navigation bar (full-screen clock display)
    """

    # Update interval in milliseconds
    UPDATE_INTERVAL_MS = 1000

    # Navigation target when tapped
    TAP_NAVIGATION_TARGET = "week"

    # Clock view doesn't show nav bar for maximum clock visibility
    SHOW_NAV_BAR = False

    # Let clock widget handle its own background
    PAINT_GRADIENT_BACKGROUND = False

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the clock view."""
        super().__init__(parent)

        self._timer: Optional[QTimer] = None
        self._setup_clock_ui()
        self._setup_timer()

    def _setup_base_style(self) -> None:
        """Override base style - let ClockWidget handle its own styling."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QWidget {{
                background-color: transparent;
                color: {theme.text_primary};
            }}
        """)

    def _setup_clock_ui(self) -> None:
        """Set up the clock view UI."""
        # Override base layout margins for full-screen centered clock
        self._content_layout.setContentsMargins(0, 0, 0, 0)
        self._content_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Create and add clock widget
        self._clock_widget = ClockWidget()
        self._content_layout.addWidget(
            self._clock_widget,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        # Ensure clock widget fills the view
        self._clock_widget.setMinimumSize(600, 400)

    def _setup_timer(self) -> None:
        """Set up the 1-second update timer."""
        self._timer = QTimer(self)
        self._timer.setInterval(self.UPDATE_INTERVAL_MS)
        self._timer.timeout.connect(self._update_clock)

    @Slot()
    def _update_clock(self) -> None:
        """Update the clock display with current time."""
        self._clock_widget.update_time()

    def on_activated(self) -> None:
        """Handle view activation - start the timer."""
        logger.debug("Clock view activated")

        # Immediately update time
        self._update_clock()

        # Start the update timer
        if self._timer and not self._timer.isActive():
            self._timer.start()
            logger.debug("Clock timer started")

    def on_deactivated(self) -> None:
        """Handle view deactivation - stop the timer to save resources."""
        logger.debug("Clock view deactivated")

        # Stop the timer to conserve resources
        if self._timer and self._timer.isActive():
            self._timer.stop()
            logger.debug("Clock timer stopped")

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Handle touch/click to navigate to calendar."""
        if event.button() == Qt.MouseButton.LeftButton:
            logger.debug("Clock tapped - navigating to calendar")
            self.navigate_to(self.TAP_NAVIGATION_TARGET)

        super().mousePressEvent(event)

    @property
    def clock_widget(self) -> ClockWidget:
        """Get the clock widget instance."""
        return self._clock_widget

    @property
    def timer(self) -> Optional[QTimer]:
        """Get the update timer instance."""
        return self._timer
