"""PySide6 application entry point.

Main entry point for the Home Dashboard UI application.
Includes memory optimization for long-running operation (2+ weeks).
"""

import gc
import logging
import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.config import get_settings
from src.controllers.inactivity import InactivityController
from src.controllers.navigation import NavigationController
from src.services.api_client import APIClient
from src.services.data_cache import DataCache
from src.theme import ThemeManager, ThemeMode
from src.views.budget_view import BudgetView
from src.views.clock_view import ClockView
from src.views.month_view import MonthView
from src.views.notes_view import NotesView
from src.views.protected_view import ProtectedView
from src.views.today_view import TodayView
from src.views.weather_view import WeatherView
from src.views.week_view import WeekView

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Main application window.

    Manages the overall application layout and services.
    """

    def __init__(self) -> None:
        """Initialize the main window."""
        super().__init__()

        self._settings = get_settings()

        # Initialize services
        self._api_client = APIClient()
        self._data_cache = DataCache()

        # Set up UI
        self._setup_window()
        self._setup_navigation()
        self._setup_inactivity_controller()
        self._connect_signals()

        # Start health check timer
        self._setup_health_check()

        # Setup memory optimization for long-running operation
        self._setup_memory_optimization()

    def _setup_window(self) -> None:
        """Configure the main window properties."""
        self.setWindowTitle("Home Dashboard")

        # Background is handled by BaseView gradient painting
        # Set transparent background on main window
        self.setStyleSheet("""
            QMainWindow {
                background-color: transparent;
            }
        """)

        # Central widget with stacked layout
        self._central_widget = QWidget()
        self.setCentralWidget(self._central_widget)

        self._main_layout = QVBoxLayout(self._central_widget)
        self._main_layout.setContentsMargins(0, 0, 0, 0)
        self._main_layout.setSpacing(0)

        # Stack for views
        self._stack = QStackedWidget()
        self._main_layout.addWidget(self._stack)

    def _setup_navigation(self) -> None:
        """Set up the navigation controller."""
        self._navigation = NavigationController(self._stack, self)

        # Register views - preloading is deferred until after window is shown
        self._navigation.register_view("clock", ClockView, preload=True)
        self._navigation.register_view("today", TodayView, preload=True)
        self._navigation.register_view("week", WeekView, preload=True)
        self._navigation.register_view("month", MonthView, preload=True)
        self._navigation.register_view("weather", WeatherView, preload=True)
        self._navigation.register_view("notes", NotesView, preload=True)

        # Register protected budget view with factory
        self._register_protected_budget_view()

        # Add callback to update nav bar on view changes
        self._navigation.add_view_change_callback(self._on_nav_view_changed)

        logger.info("Navigation controller initialized")

        # Navigate to default view (today) - this preloads today immediately
        self._navigation.navigate_to("today")

    def _register_protected_budget_view(self) -> None:
        """Register the budget view wrapped in PIN protection."""

        def create_budget_protected_view():
            """Factory function for creating protected budget view."""
            protected_view = ProtectedView(
                view_name="budget",
                display_name="Budget",
                content_view_class=BudgetView,
                api_client=self._api_client,
            )
            # Pass API client to content view when it's created
            protected_view.access_granted.connect(
                lambda: self._configure_budget_view(protected_view)
            )
            return protected_view

        self._navigation.register_view(
            "budget",
            create_budget_protected_view,
            preload=False,
        )

    def _configure_budget_view(self, protected_view: ProtectedView) -> None:
        """Configure the budget view after PIN verification.

        Args:
            protected_view: The protected view wrapper.
        """
        if protected_view.content_view:
            protected_view.content_view.set_api_client(self._api_client)

    def _setup_inactivity_controller(self) -> None:
        """Set up the inactivity timeout controller."""
        self._inactivity = InactivityController(
            timeout_seconds=self._settings.display.inactivity_timeout,
            parent=self,
        )

        # Connect navigation activity to inactivity controller
        self._navigation.user_activity.connect(self._inactivity.on_user_activity)
        self._navigation.view_changed.connect(self._inactivity.on_view_changed)

        # Connect inactivity timeout to return to clock
        self._inactivity.inactivity_timeout.connect(self._on_inactivity_timeout)

        logger.info(
            f"Inactivity controller initialized: {self._settings.display.inactivity_timeout}s timeout"
        )

    def _on_inactivity_timeout(self) -> None:
        """Handle inactivity timeout - return to today view."""
        logger.info("Inactivity timeout - returning to today")
        self._navigation.go_home()

    def _on_nav_view_changed(self, view_name: str) -> None:
        """Update nav bar state when view changes.

        Args:
            view_name: Name of the new current view.
        """
        # Update nav bar in all views that have one
        for vn in self._navigation._views:
            view = self._navigation.get_view(vn)
            if view and hasattr(view, 'set_nav_bar_current_view'):
                view.set_nav_bar_current_view(view_name)

    def _connect_signals(self) -> None:
        """Connect service signals."""
        # API client signals
        self._api_client.connection_status_changed.connect(
            self._on_connection_changed
        )

        # Navigation signals
        self._navigation.view_changed.connect(self._on_view_changed)

    def _setup_health_check(self) -> None:
        """Set up periodic health check."""
        self._health_timer = QTimer(self)
        self._health_timer.timeout.connect(self._check_health)
        self._health_timer.start(30000)  # Check every 30 seconds

        # Initial health check
        QTimer.singleShot(1000, self._check_health)

    def _setup_memory_optimization(self) -> None:
        """Set up periodic memory optimization for long-running operation.

        Runs garbage collection periodically to prevent memory buildup
        during 2+ weeks of continuous operation.
        """
        # Memory cleanup every hour
        self._gc_timer = QTimer(self)
        self._gc_timer.timeout.connect(self._perform_memory_cleanup)
        self._gc_timer.start(3600000)  # 1 hour in ms

        logger.info("Memory optimization timer initialized")

    def _perform_memory_cleanup(self) -> None:
        """Perform periodic memory cleanup.

        Runs garbage collection and logs memory status.
        """
        # Force garbage collection
        gc.collect()

        # Log memory stats if available
        try:
            import resource
            memory_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
            logger.info(f"Memory cleanup: {memory_mb:.1f} MB")
        except (ImportError, AttributeError):
            logger.debug("Memory cleanup performed")

    def _check_health(self) -> None:
        """Perform health check against backend."""
        self._api_client.get_health_async(
            on_success=self._on_health_success,
            on_error=self._on_health_error,
        )

    def _on_health_success(self, data: dict) -> None:
        """Handle successful health check."""
        logger.debug(f"Health check: {data.get('status', 'unknown')}")

    def _on_health_error(self, error: str) -> None:
        """Handle health check failure."""
        logger.warning(f"Health check failed: {error}")

    def _on_connection_changed(self, connected: bool) -> None:
        """Handle backend connection status change."""
        status = "connected" if connected else "disconnected"
        logger.info(f"Backend {status}")

    def _on_view_changed(self, view_name: str) -> None:
        """Handle view change."""
        logger.debug(f"View changed to: {view_name}")

    @property
    def api_client(self) -> APIClient:
        """Get the API client instance."""
        return self._api_client

    @property
    def data_cache(self) -> DataCache:
        """Get the data cache instance."""
        return self._data_cache

    @property
    def navigation(self) -> NavigationController:
        """Get the navigation controller."""
        return self._navigation

    @property
    def inactivity_controller(self) -> InactivityController:
        """Get the inactivity controller."""
        return self._inactivity

    def closeEvent(self, event) -> None:
        """Handle window close."""
        logger.info("Application closing...")
        self._health_timer.stop()
        self._gc_timer.stop()
        self._inactivity.stop()
        event.accept()


def setup_logging() -> None:
    """Configure application logging."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )


def create_application() -> QApplication:
    """Create and configure the Qt application.

    Returns:
        Configured QApplication instance.
    """
    app = QApplication(sys.argv)
    app.setApplicationName("Home Dashboard")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("HomeDashboard")

    return app


def run_app() -> int:
    """Run the application.

    Returns:
        Exit code.
    """
    setup_logging()
    logger.info("Starting Home Dashboard UI...")

    # Get settings
    settings = get_settings()

    # Initialize theme from settings
    theme_mode = ThemeMode.DARK
    if settings.theme.mode.lower() == "light":
        theme_mode = ThemeMode.LIGHT
    ThemeManager.set_mode(theme_mode)
    logger.info(f"Theme initialized: {theme_mode.value} mode")

    # Create application
    app = create_application()

    # Create main window
    window = MainWindow()

    # Configure kiosk mode for production display
    if settings.display.fullscreen:
        # Remove window frame for true kiosk mode
        window.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
        )
        # Hide mouse cursor for touch-only interface
        window.setCursor(Qt.CursorShape.BlankCursor)
        window.showFullScreen()
        logger.info("Started in fullscreen kiosk mode")
    else:
        # Development mode with window frame
        window.resize(800, 480)  # Default Pi display size
        window.show()
        logger.info("Started in windowed mode")

    # Start deferred operations after window is shown
    # This ensures the UI is responsive immediately
    QTimer.singleShot(200, lambda: _start_deferred_operations(window))

    logger.info("Application started")

    # Run event loop
    return app.exec()


def _start_deferred_operations(window: MainWindow) -> None:
    """Start operations that should run after the window is visible.

    Args:
        window: The main application window.
    """
    # Start preloading additional views
    window.navigation.start_preloading(delay_ms=100)

    # Start inactivity tracking
    window.inactivity_controller.start()

    logger.debug("Deferred operations started")


if __name__ == "__main__":
    sys.exit(run_app())
