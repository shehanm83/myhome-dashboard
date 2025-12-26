"""Screen navigation controller using QStackedWidget.

Manages screen transitions and view lifecycle.
"""

import logging
from typing import Dict, Optional, Type

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QStackedWidget, QWidget

from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class NavigationController(QObject):
    """Manages navigation between views using QStackedWidget.

    Handles view registration, preloading, and smooth transitions.

    Signals:
        view_changed: Emitted when the current view changes.
        transition_started: Emitted when a transition begins.
        transition_completed: Emitted when a transition ends.
    """

    view_changed = Signal(str)  # View name
    transition_started = Signal(str, str)  # from_view, to_view
    transition_completed = Signal(str, str)  # from_view, to_view

    # Default view to show
    DEFAULT_VIEW = "clock"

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

    def register_view(
        self,
        name: str,
        view_class: Type[BaseView],
        preload: bool = True,
    ) -> None:
        """Register a view class for navigation.

        Args:
            name: Unique name for the view.
            view_class: View class to instantiate.
            preload: If True, instantiate the view immediately.
        """
        if name in self._view_classes:
            logger.warning(f"View '{name}' already registered, replacing.")

        self._view_classes[name] = view_class

        if preload:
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

        # Show new view
        self._stack.setCurrentWidget(to_view)

        # Activate new view
        to_view.activate()

        # Emit signals
        self.view_changed.emit(name)
        self.transition_completed.emit(from_view_name or "", name)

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
        """Navigate to the default home view.

        Returns:
            True if navigation succeeded.
        """
        return self.navigate_to(self.DEFAULT_VIEW)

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
