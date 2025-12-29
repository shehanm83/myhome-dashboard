"""Screen navigation controller using QStackedWidget.

Manages screen transitions and view lifecycle with optimizations
for sub-100ms screen transitions on resource-constrained devices.
"""

import logging
from typing import Callable, Dict, List, Optional, Set, Type

from PySide6.QtCore import QElapsedTimer, QObject, QTimer, Signal
from PySide6.QtWidgets import QStackedWidget

from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class NavigationController(QObject):
    """Manages navigation between views using QStackedWidget.

    Handles view registration, preloading, and smooth transitions.
    Optimized for sub-100ms screen transitions through preloading
    and efficient widget switching.

    Signals:
        view_changed: Emitted when the current view changes.
        transition_started: Emitted when a transition begins.
        transition_completed: Emitted when a transition ends.
        user_activity: Emitted on any navigation action (for inactivity tracking).
    """

    view_changed = Signal(str)  # View name
    transition_started = Signal(str, str)  # from_view, to_view
    transition_completed = Signal(str, str)  # from_view, to_view
    user_activity = Signal()  # Emitted on navigation for inactivity tracking

    # Default view to show
    DEFAULT_VIEW = "today"

    # Performance target (milliseconds)
    TRANSITION_TARGET_MS = 100

    def __init__(
        self,
        stack: QStackedWidget,
        parent: Optional[QObject] = None,
    ) -> None:
        """Initialize the navigation controller.

        Args:
            stack: QStackedWidget to manage views.
            parent: Parent QObject.
        """
        super().__init__(parent)

        self._stack = stack
        self._views: Dict[str, BaseView] = {}
        self._view_classes: Dict[str, Type[BaseView]] = {}
        self._current_view: Optional[str] = None
        self._previous_view: Optional[str] = None
        self._preload_queue: List[str] = []
        self._preload_timer: Optional[QTimer] = None
        self._transition_timer = QElapsedTimer()
        self._last_transition_ms: float = 0.0
        self._view_change_callbacks: List[Callable[[str], None]] = []
        self._protected_views: Set[str] = set()  # Views that require PIN

    def register_view(
        self,
        name: str,
        view_class: Type[BaseView],
        preload: bool = True,
        protected: bool = False,
    ) -> None:
        """Register a view class for navigation.

        Args:
            name: Unique name for the view.
            view_class: View class to instantiate.
            preload: If True, queue the view for preloading.
            protected: If True, mark view as requiring PIN authentication.
        """
        if name in self._view_classes:
            logger.warning(f"View '{name}' already registered, replacing.")

        self._view_classes[name] = view_class

        if protected:
            self._protected_views.add(name)
            logger.debug(f"Registered protected view: {name}")

        if preload:
            # Queue for deferred preloading to avoid blocking startup
            self._preload_queue.append(name)

    def add_view_change_callback(self, callback: Callable[[str], None]) -> None:
        """Add a callback to be called on view changes.

        Args:
            callback: Function taking view name as argument.
        """
        self._view_change_callbacks.append(callback)

    def remove_view_change_callback(self, callback: Callable[[str], None]) -> None:
        """Remove a view change callback.

        Args:
            callback: Previously added callback function.
        """
        if callback in self._view_change_callbacks:
            self._view_change_callbacks.remove(callback)

    def start_preloading(self, delay_ms: int = 100) -> None:
        """Start deferred preloading of queued views.

        Call this after the main window is shown to avoid
        blocking the initial display.

        Args:
            delay_ms: Delay between preloading each view.
        """
        if not self._preload_queue:
            logger.debug("No views queued for preloading")
            return

        logger.info(f"Starting preload of {len(self._preload_queue)} views")

        self._preload_timer = QTimer(self)
        self._preload_timer.timeout.connect(self._preload_next)
        self._preload_timer.start(delay_ms)

    def _preload_next(self) -> None:
        """Preload the next view in the queue."""
        if not self._preload_queue:
            if self._preload_timer:
                self._preload_timer.stop()
                self._preload_timer = None
            logger.info("View preloading complete")
            return

        name = self._preload_queue.pop(0)
        if name not in self._views:
            self._preload_view(name)

    def _preload_view(self, name: str) -> BaseView:
        """Preload a view by instantiating it.

        Args:
            name: Name of the view to preload.

        Returns:
            Instantiated view.
        """
        if name in self._views:
            return self._views[name]

        if name not in self._view_classes:
            raise ValueError(f"View '{name}' not registered")

        view_class = self._view_classes[name]
        view = view_class()

        # Connect navigation signal
        view.navigation_requested.connect(self.navigate_to)

        # Add to stack
        self._stack.addWidget(view)
        self._views[name] = view

        logger.debug(f"Preloaded view: {name}")
        return view

    def _get_or_create_view(self, name: str) -> BaseView:
        """Get existing view or create it lazily.

        Args:
            name: Name of the view.

        Returns:
            View instance.
        """
        if name in self._views:
            return self._views[name]

        return self._preload_view(name)

    def navigate_to(self, name: str) -> bool:
        """Navigate to a named view.

        Optimized for sub-100ms transitions through preloading.

        Args:
            name: Name of the view to navigate to.

        Returns:
            True if navigation succeeded, False otherwise.
        """
        if name not in self._view_classes:
            logger.error(f"Cannot navigate to unknown view: {name}")
            return False

        if name == self._current_view:
            logger.debug(f"Already on view: {name}")
            return True

        # Start timing the transition
        self._transition_timer.start()

        # Get views
        from_view_name = self._current_view
        to_view = self._get_or_create_view(name)

        # Emit transition started
        self.transition_started.emit(from_view_name or "", name)

        # Deactivate current view
        if self._current_view and self._current_view in self._views:
            current_view = self._views[self._current_view]
            current_view.deactivate()

        # Update state
        self._previous_view = self._current_view
        self._current_view = name

        # Show new view - this is the critical path for performance
        self._stack.setCurrentWidget(to_view)

        # Activate new view
        to_view.activate()

        # Measure transition time
        self._last_transition_ms = self._transition_timer.elapsed()

        # Log performance
        if self._last_transition_ms > self.TRANSITION_TARGET_MS:
            logger.warning(
                f"Transition to '{name}' took {self._last_transition_ms:.1f}ms "
                f"(target: {self.TRANSITION_TARGET_MS}ms)"
            )
        else:
            logger.debug(
                f"Transition to '{name}' completed in {self._last_transition_ms:.1f}ms"
            )

        # Emit signals
        self.view_changed.emit(name)
        self.transition_completed.emit(from_view_name or "", name)
        self.user_activity.emit()

        # Notify callbacks
        for callback in self._view_change_callbacks:
            try:
                callback(name)
            except Exception as e:
                logger.error(f"View change callback error: {e}")

        logger.info(f"Navigated to: {name}")
        return True

    def go_back(self) -> bool:
        """Navigate to the previous view.

        Returns:
            True if navigation succeeded, False if no previous view.
        """
        if self._previous_view:
            return self.navigate_to(self._previous_view)
        return False

    def go_home(self) -> bool:
        """Navigate to the default home view (today).

        Returns:
            True if navigation succeeded.
        """
        return self.navigate_to(self.DEFAULT_VIEW)

    @property
    def last_transition_ms(self) -> float:
        """Get the duration of the last transition in milliseconds."""
        return self._last_transition_ms

    def is_preloading(self) -> bool:
        """Check if view preloading is in progress."""
        return bool(self._preload_queue) or (
            self._preload_timer is not None and self._preload_timer.isActive()
        )

    @property
    def current_view(self) -> Optional[str]:
        """Get the name of the current view."""
        return self._current_view

    @property
    def previous_view(self) -> Optional[str]:
        """Get the name of the previous view."""
        return self._previous_view

    def get_view(self, name: str) -> Optional[BaseView]:
        """Get a view instance by name.

        Args:
            name: Name of the view.

        Returns:
            View instance or None if not found/loaded.
        """
        return self._views.get(name)

    def preload_all(self) -> None:
        """Preload all registered views.

        Call this during startup to ensure instant transitions.
        """
        for name in self._view_classes:
            if name not in self._views:
                self._preload_view(name)

    def view_count(self) -> int:
        """Get the number of registered views."""
        return len(self._view_classes)

    def loaded_view_count(self) -> int:
        """Get the number of loaded (instantiated) views."""
        return len(self._views)

    def is_protected_view(self, name: str) -> bool:
        """Check if a view requires PIN authentication.

        Args:
            name: Name of the view.

        Returns:
            True if view is protected, False otherwise.
        """
        return name in self._protected_views

    def get_protected_views(self) -> Set[str]:
        """Get the set of protected view names.

        Returns:
            Set of view names that require PIN.
        """
        return self._protected_views.copy()
