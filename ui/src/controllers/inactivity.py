"""Inactivity timeout controller.

Tracks user activity and returns to the clock view after
a configurable period of inactivity.
"""

import logging
from typing import Optional

from PySide6.QtCore import QObject, QTimer, Signal

logger = logging.getLogger(__name__)


class InactivityController(QObject):
    """Manages inactivity timeout for the dashboard.

    Tracks user activity (touch, navigation) and triggers a
    return to the default clock view after a period of inactivity.

    Signals:
        inactivity_timeout: Emitted when inactivity timeout is reached.
        activity_detected: Emitted when user activity is detected.
        timeout_warning: Emitted shortly before timeout (optional warning).
    """

    inactivity_timeout = Signal()
    activity_detected = Signal()
    timeout_warning = Signal(int)  # Seconds remaining

    # Default timeout in seconds
    DEFAULT_TIMEOUT_SECONDS = 120

    # Warning threshold (emit warning when this many seconds remain)
    WARNING_THRESHOLD_SECONDS = 10

    def __init__(
        self,
        timeout_seconds: Optional[int] = None,
        parent: Optional[QObject] = None,
    ) -> None:
        """Initialize the inactivity controller.

        Args:
            timeout_seconds: Seconds of inactivity before timeout.
                           Defaults to DEFAULT_TIMEOUT_SECONDS.
            parent: Parent QObject.
        """
        super().__init__(parent)

        self._timeout_seconds = timeout_seconds or self.DEFAULT_TIMEOUT_SECONDS
        self._enabled = True
        self._is_ticking = False
        self._seconds_remaining = self._timeout_seconds
        self._exempt_views: set[str] = {"clock"}  # Views that don't trigger timeout

        # Main inactivity timer - fires every second for countdown
        self._timer = QTimer(self)
        self._timer.setInterval(1000)  # 1 second
        self._timer.timeout.connect(self._on_tick)

        # Current view tracking
        self._current_view: Optional[str] = None

        logger.info(f"Inactivity controller initialized: {self._timeout_seconds}s timeout")

    def start(self) -> None:
        """Start tracking inactivity.

        Call this after the application is fully initialized.
        """
        if not self._enabled:
            logger.debug("Inactivity tracking disabled, not starting")
            return

        self._reset_timer()
        self._is_ticking = True
        self._timer.start()
        logger.debug("Inactivity tracking started")

    def stop(self) -> None:
        """Stop tracking inactivity."""
        self._timer.stop()
        self._is_ticking = False
        logger.debug("Inactivity tracking stopped")

    def reset(self) -> None:
        """Reset the inactivity timer.

        Call this on any user activity.
        """
        if not self._enabled or not self._is_ticking:
            return

        self._reset_timer()
        self.activity_detected.emit()
        logger.debug("Inactivity timer reset")

    def _reset_timer(self) -> None:
        """Reset the internal countdown."""
        self._seconds_remaining = self._timeout_seconds

    def _on_tick(self) -> None:
        """Handle timer tick (every second)."""
        # Don't count down if on an exempt view
        if self._current_view in self._exempt_views:
            self._reset_timer()
            return

        self._seconds_remaining -= 1

        # Emit warning if approaching timeout
        if (
            self._seconds_remaining <= self.WARNING_THRESHOLD_SECONDS
            and self._seconds_remaining > 0
        ):
            self.timeout_warning.emit(self._seconds_remaining)

        # Check for timeout
        if self._seconds_remaining <= 0:
            logger.info("Inactivity timeout reached")
            self.inactivity_timeout.emit()
            self._reset_timer()

    def on_user_activity(self) -> None:
        """Handle user activity event.

        Connect this to navigation and touch events.
        """
        self.reset()

    def on_view_changed(self, view_name: str) -> None:
        """Handle view change event.

        Args:
            view_name: Name of the new current view.
        """
        self._current_view = view_name

        # Reset timer on navigation (user activity)
        self.reset()

        # If navigating to an exempt view, reset timer
        if view_name in self._exempt_views:
            logger.debug(f"View '{view_name}' is exempt from inactivity timeout")

    def set_timeout(self, seconds: int) -> None:
        """Set the inactivity timeout.

        Args:
            seconds: Timeout in seconds.
        """
        if seconds < 1:
            logger.warning("Timeout must be at least 1 second")
            return

        self._timeout_seconds = seconds
        self._reset_timer()
        logger.info(f"Inactivity timeout set to {seconds}s")

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable inactivity tracking.

        Args:
            enabled: Whether to enable tracking.
        """
        self._enabled = enabled

        if enabled and not self._is_ticking:
            self.start()
        elif not enabled and self._is_ticking:
            self.stop()

        logger.info(f"Inactivity tracking {'enabled' if enabled else 'disabled'}")

    def add_exempt_view(self, view_name: str) -> None:
        """Add a view that should not trigger inactivity timeout.

        Args:
            view_name: Name of the view to exempt.
        """
        self._exempt_views.add(view_name)
        logger.debug(f"View '{view_name}' added to exempt list")

    def remove_exempt_view(self, view_name: str) -> None:
        """Remove a view from the exempt list.

        Args:
            view_name: Name of the view to remove from exemption.
        """
        self._exempt_views.discard(view_name)
        logger.debug(f"View '{view_name}' removed from exempt list")

    @property
    def timeout_seconds(self) -> int:
        """Get the current timeout setting in seconds."""
        return self._timeout_seconds

    @property
    def seconds_remaining(self) -> int:
        """Get seconds remaining until timeout."""
        return self._seconds_remaining

    @property
    def is_enabled(self) -> bool:
        """Check if inactivity tracking is enabled."""
        return self._enabled

    @property
    def is_active(self) -> bool:
        """Check if the timer is actively counting."""
        return self._is_ticking and self._timer.isActive()

    @property
    def exempt_views(self) -> set[str]:
        """Get the set of exempt view names."""
        return self._exempt_views.copy()
