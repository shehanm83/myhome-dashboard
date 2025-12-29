"""Backend API client with error handling.

Provides a typed interface for communicating with the backend API.
Includes automatic recovery and cached data fallback when backend is unavailable.
"""

import logging
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests
from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, Signal, Slot

from src.config import get_settings

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Exception raised for API errors."""

    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


class WorkerSignals(QObject):
    """Signals for background API workers."""

    finished = Signal(object)  # Result data
    error = Signal(str)  # Error message


class APIWorker(QRunnable):
    """Background worker for API requests.

    Runs API calls in a separate thread to avoid blocking the UI.
    All network/IO operations run on QThreadPool to ensure non-blocking UI.
    """

    def __init__(self, func: Callable, *args, **kwargs):
        """Initialize the worker.

        Args:
            func: Function to execute.
            *args: Positional arguments for the function.
            **kwargs: Keyword arguments for the function.
        """
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()
        self.setAutoDelete(True)

    @Slot()
    def run(self) -> None:
        """Execute the API call in background thread."""
        try:
            result = self.func(*self.args, **self.kwargs)
            self.signals.finished.emit(result)
        except Exception as e:
            logger.exception(f"API worker error: {e}")
            self.signals.error.emit(str(e))


class APIClient(QObject):
    """Client for communicating with the backend API.

    Provides both synchronous and asynchronous methods for API calls.
    Includes automatic recovery detection and backend unavailable handling.

    Signals:
        connection_status_changed: Emitted when backend connectivity changes.
        health_updated: Emitted when health check completes.
        backend_recovered: Emitted when backend becomes available after outage.
    """

    connection_status_changed = Signal(bool)  # is_connected
    health_updated = Signal(dict)  # health data
    backend_recovered = Signal()  # Emitted when backend comes back online

    # Recovery check interval (seconds)
    RECOVERY_CHECK_INTERVAL = 10

    def __init__(self, parent: Optional[QObject] = None) -> None:
        """Initialize the API client.

        Args:
            parent: Parent QObject.
        """
        super().__init__(parent)

        settings = get_settings()
        self._base_url = settings.backend.url.rstrip("/")
        self._timeout = settings.backend.timeout_seconds
        self._retry_count = settings.backend.retry_count

        self._is_connected = False
        self._was_connected = False  # Track previous state for recovery detection
        self._last_successful_request = 0.0
        self._thread_pool = QThreadPool.globalInstance()
        self._pending_recovery_callbacks: List[Callable] = []

        # Recovery check timer
        self._recovery_timer: Optional[QTimer] = None

    @property
    def is_connected(self) -> bool:
        """Check if backend is currently reachable."""
        return self._is_connected

    @property
    def seconds_since_last_success(self) -> float:
        """Get seconds since last successful API request."""
        if self._last_successful_request == 0:
            return float("inf")
        return time.time() - self._last_successful_request

    def start_recovery_monitoring(self) -> None:
        """Start monitoring for backend recovery.

        Called when backend becomes unavailable.
        """
        if self._recovery_timer is None:
            self._recovery_timer = QTimer(self)
            self._recovery_timer.timeout.connect(self._check_recovery)

        if not self._recovery_timer.isActive():
            self._recovery_timer.start(self.RECOVERY_CHECK_INTERVAL * 1000)
            logger.info("Started backend recovery monitoring")

    def stop_recovery_monitoring(self) -> None:
        """Stop monitoring for backend recovery."""
        if self._recovery_timer and self._recovery_timer.isActive():
            self._recovery_timer.stop()
            logger.debug("Stopped backend recovery monitoring")

    def _check_recovery(self) -> None:
        """Check if backend has recovered."""
        self.get_health_async(
            on_success=self._on_recovery_check_success,
            on_error=self._on_recovery_check_error,
        )

    def _on_recovery_check_success(self, data: dict) -> None:
        """Handle successful recovery check."""
        if not self._is_connected:
            self._is_connected = True
            self._was_connected = True
            self.connection_status_changed.emit(True)
            self.backend_recovered.emit()
            self.stop_recovery_monitoring()
            self._execute_recovery_callbacks()
            logger.info("Backend recovered")

    def _on_recovery_check_error(self, error: str) -> None:
        """Handle failed recovery check."""
        logger.debug(f"Backend still unavailable: {error}")

    def add_recovery_callback(self, callback: Callable) -> None:
        """Add a callback to execute when backend recovers.

        Args:
            callback: Function to call on recovery.
        """
        if callback not in self._pending_recovery_callbacks:
            self._pending_recovery_callbacks.append(callback)

    def _execute_recovery_callbacks(self) -> None:
        """Execute all pending recovery callbacks."""
        callbacks = self._pending_recovery_callbacks.copy()
        self._pending_recovery_callbacks.clear()

        for callback in callbacks:
            try:
                callback()
            except Exception as e:
                logger.error(f"Recovery callback error: {e}")

    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs,
    ) -> Optional[Dict[str, Any]]:
        """Make an HTTP request to the backend.

        Args:
            method: HTTP method (GET, POST, PATCH, DELETE).
            endpoint: API endpoint path.
            **kwargs: Additional arguments for requests.

        Returns:
            Response JSON data or None on error.

        Raises:
            APIError: If request fails after retries.
        """
        url = f"{self._base_url}{endpoint}"
        kwargs.setdefault("timeout", self._timeout)

        last_error = None
        for attempt in range(self._retry_count):
            try:
                response = requests.request(method, url, **kwargs)

                # Update connection status and track success
                self._last_successful_request = time.time()
                if not self._is_connected:
                    was_disconnected = self._was_connected
                    self._is_connected = True
                    self._was_connected = True
                    self.connection_status_changed.emit(True)
                    self.stop_recovery_monitoring()

                    # Emit recovery signal if we were previously connected
                    if was_disconnected:
                        self.backend_recovered.emit()
                        self._execute_recovery_callbacks()
                        logger.info("Backend connection recovered")

                if response.status_code >= 400:
                    raise APIError(
                        f"HTTP {response.status_code}: {response.text}",
                        status_code=response.status_code,
                    )

                if response.status_code == 204:
                    return None

                return response.json()

            except requests.exceptions.RequestException as e:
                last_error = e
                logger.warning(
                    f"API request failed (attempt {attempt + 1}/"
                    f"{self._retry_count}): {e}"
                )

                # Update connection status on final failure
                if attempt == self._retry_count - 1 and self._is_connected:
                    self._is_connected = False
                    self.connection_status_changed.emit(False)
                    self.start_recovery_monitoring()

        raise APIError(
            f"Request failed after {self._retry_count} attempts: {last_error}"
        )

    def _run_async(
        self,
        func: Callable,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
        *args,
        **kwargs,
    ) -> None:
        """Run an API call asynchronously.

        Args:
            func: Function to execute.
            on_success: Callback for successful result.
            on_error: Callback for errors.
            *args: Positional arguments for the function.
            **kwargs: Keyword arguments for the function.
        """
        worker = APIWorker(func, *args, **kwargs)

        if on_success:
            worker.signals.finished.connect(on_success)
        if on_error:
            worker.signals.error.connect(on_error)

        self._thread_pool.start(worker)

    # Health endpoint
    def get_health(self) -> Dict[str, Any]:
        """Get backend health status synchronously."""
        return self._make_request("GET", "/health")

    def get_health_async(
        self,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get backend health status asynchronously."""
        self._run_async(self.get_health, on_success, on_error)

    # Settings endpoints
    def get_settings(self) -> Dict[str, Any]:
        """Get system settings synchronously."""
        return self._make_request("GET", "/settings")

    def get_settings_async(
        self,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get system settings asynchronously."""
        self._run_async(self.get_settings, on_success, on_error)

    def update_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """Update system settings synchronously."""
        return self._make_request("PATCH", "/settings", json=settings)

    # Today endpoint
    def get_today(self, density: str = "standard") -> Dict[str, Any]:
        """Get today's dashboard data synchronously."""
        return self._make_request("GET", "/today", params={"density": density})

    def get_today_async(
        self,
        density: str = "standard",
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get today's dashboard data asynchronously."""
        self._run_async(lambda: self.get_today(density), on_success, on_error)

    # Week endpoint
    def get_week(self, density: str = "standard") -> Dict[str, Any]:
        """Get weekly calendar data synchronously."""
        return self._make_request("GET", "/week", params={"density": density})

    def get_week_async(
        self,
        density: str = "standard",
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get weekly calendar data asynchronously."""
        self._run_async(lambda: self.get_week(density), on_success, on_error)

    # Month endpoint
    def get_month(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Get monthly calendar data synchronously."""
        params = {}
        if year:
            params["year"] = year
        if month:
            params["month"] = month
        return self._make_request("GET", "/month", params=params)

    def get_month_async(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get monthly calendar data asynchronously."""
        self._run_async(lambda: self.get_month(year, month), on_success, on_error)

    # Weather endpoint
    def get_weather(self) -> Dict[str, Any]:
        """Get weather data synchronously."""
        return self._make_request("GET", "/weather")

    def get_weather_async(
        self,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get weather data asynchronously."""
        self._run_async(self.get_weather, on_success, on_error)

    # Temperature endpoint
    def get_temperature(self) -> Dict[str, Any]:
        """Get temperature data synchronously."""
        return self._make_request("GET", "/temperature")

    def get_temperature_async(
        self,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get temperature data asynchronously."""
        self._run_async(self.get_temperature, on_success, on_error)

    # Notes endpoints
    def get_notes(self) -> Dict[str, Any]:
        """Get all notes synchronously."""
        return self._make_request("GET", "/notes")

    def get_notes_async(
        self,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get all notes asynchronously."""
        self._run_async(self.get_notes, on_success, on_error)

    # Reminders endpoints
    def get_reminders(self) -> Dict[str, Any]:
        """Get active reminders synchronously."""
        return self._make_request("GET", "/reminders")

    def get_reminders_async(
        self,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get active reminders asynchronously."""
        self._run_async(self.get_reminders, on_success, on_error)

    # Protected view verification
    def verify_pin(self, view_name: str, pin: str) -> Dict[str, Any]:
        """Verify PIN for protected view synchronously."""
        return self._make_request(
            "POST",
            f"/protected/{view_name}/verify",
            json={"pin": pin},
        )

    # Budget endpoints
    def get_budget_summary(self, months: int = 5) -> Dict[str, Any]:
        """Get budget summary synchronously."""
        return self._make_request(
            "GET",
            "/budget/summary",
            params={"months": months},
        )

    def get_budget_summary_async(
        self,
        months: int = 5,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get budget summary asynchronously."""
        self._run_async(
            lambda: self.get_budget_summary(months),
            on_success,
            on_error,
        )

    def get_budget_categories(self) -> List[Dict[str, Any]]:
        """Get budget categories synchronously."""
        return self._make_request("GET", "/budget/categories")

    def get_budget_categories_async(
        self,
        on_success: Optional[Callable] = None,
        on_error: Optional[Callable] = None,
    ) -> None:
        """Get budget categories asynchronously."""
        self._run_async(self.get_budget_categories, on_success, on_error)
