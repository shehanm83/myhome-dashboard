"""Base QWidget class for all views.

Provides common functionality and styling for dashboard views,
including optional navigation bar integration and theme support.
"""

from typing import Optional

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter
from PySide6.QtWidgets import QFrame, QVBoxLayout, QWidget

from src.components.nav_bar import NavigationBar
from src.theme import ThemeManager


class BaseView(QWidget):
    """Base class for all dashboard views.

    Provides common layout, styling, and navigation functionality.
    Optionally includes a bottom navigation bar for quick screen switching.
    Uses the theme system for consistent styling across light/dark modes.

    Signals:
        view_activated: Emitted when the view becomes active.
        view_deactivated: Emitted when the view becomes inactive.
        navigation_requested: Emitted when navigation to another view is requested.
        user_activity: Emitted on any user interaction (for inactivity tracking).
    """

    view_activated = Signal()
    view_deactivated = Signal()
    navigation_requested = Signal(str)  # View name to navigate to
    user_activity = Signal()  # Emitted on user interaction

    # Whether to show navigation bar in this view (override in subclasses)
    SHOW_NAV_BAR = True

    # Whether to paint gradient background (override in subclasses if needed)
    PAINT_GRADIENT_BACKGROUND = True

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        show_nav_bar: Optional[bool] = None,
    ) -> None:
        """Initialize the base view.

        Args:
            parent: Parent widget.
            show_nav_bar: Override for showing navigation bar.
                         If None, uses class SHOW_NAV_BAR attribute.
        """
        super().__init__(parent)

        self._is_active = False
        self._show_nav_bar = show_nav_bar if show_nav_bar is not None else self.SHOW_NAV_BAR
        self._nav_bar: Optional[NavigationBar] = None

        self._setup_base_style()
        self._setup_base_layout()

        # Register for theme changes
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_base_style(self) -> None:
        """Configure base styling for the view."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QWidget {{
                background-color: transparent;
                color: {theme.text_primary};
            }}
            QLabel {{
                background-color: transparent;
            }}
        """)

    def _setup_base_layout(self) -> None:
        """Set up the base layout structure."""
        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(0, 0, 0, 0)
        self._main_layout.setSpacing(0)

        # Content container (stretches to fill available space)
        self._content_widget = QWidget()
        self._content_widget.setStyleSheet("background-color: transparent;")
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setContentsMargins(16, 16, 16, 16)
        self._content_layout.setSpacing(8)

        self._main_layout.addWidget(self._content_widget, stretch=1)

        # Navigation bar at bottom (optional)
        if self._show_nav_bar:
            self._nav_bar = NavigationBar()
            self._nav_bar.navigation_requested.connect(self._on_nav_bar_navigation)
            self._main_layout.addWidget(self._nav_bar)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes.

        Args:
            theme: New theme colors.
        """
        self._setup_base_style()
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the gradient background.

        Args:
            event: Paint event.
        """
        if self.PAINT_GRADIENT_BACKGROUND:
            theme = ThemeManager.get_theme()
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)

            # Create gradient
            gradient = QLinearGradient(0, 0, self.width(), self.height())
            gradient.setColorAt(0, QColor(theme.background_primary))
            gradient.setColorAt(1, QColor(theme.background_secondary))

            # Fill entire widget
            painter.fillRect(self.rect(), gradient)
            painter.end()

        super().paintEvent(event)

    def _on_nav_bar_navigation(self, view_name: str) -> None:
        """Handle navigation request from the nav bar.

        Args:
            view_name: Name of the view to navigate to.
        """
        self.user_activity.emit()
        self.navigation_requested.emit(view_name)

    @property
    def content_layout(self) -> QVBoxLayout:
        """Get the content layout for adding view-specific widgets."""
        return self._content_layout

    @property
    def is_active(self) -> bool:
        """Check if this view is currently active."""
        return self._is_active

    @property
    def nav_bar(self) -> Optional[NavigationBar]:
        """Get the navigation bar instance, if present."""
        return self._nav_bar

    def set_nav_bar_current_view(self, view_name: str) -> None:
        """Update the navigation bar to show the current view.

        Args:
            view_name: Name of the current active view.
        """
        if self._nav_bar:
            self._nav_bar.set_current_view(view_name)

    def show_nav_bar(self) -> None:
        """Show the navigation bar."""
        if self._nav_bar:
            self._nav_bar.show_bar()

    def hide_nav_bar(self) -> None:
        """Hide the navigation bar."""
        if self._nav_bar:
            self._nav_bar.hide_bar()

    def activate(self) -> None:
        """Called when the view becomes active.

        Override in subclasses to perform activation logic.
        """
        self._is_active = True
        self.view_activated.emit()
        self.on_activated()

    def deactivate(self) -> None:
        """Called when the view becomes inactive.

        Override in subclasses to perform deactivation logic.
        """
        self._is_active = False
        self.view_deactivated.emit()
        self.on_deactivated()

    def on_activated(self) -> None:
        """Hook for subclasses to handle activation.

        Override this method to perform view-specific activation logic,
        such as starting timers or refreshing data.
        """
        pass

    def on_deactivated(self) -> None:
        """Hook for subclasses to handle deactivation.

        Override this method to perform view-specific deactivation logic,
        such as stopping timers or releasing resources.
        """
        pass

    def navigate_to(self, view_name: str) -> None:
        """Request navigation to another view.

        Args:
            view_name: Name of the view to navigate to.
        """
        self.navigation_requested.emit(view_name)

    def create_title_font(self, size: int = 24) -> QFont:
        """Create a font for titles.

        Args:
            size: Font size in points.

        Returns:
            Configured QFont instance.
        """
        font = QFont()
        font.setPointSize(size)
        font.setBold(True)
        return font

    def create_body_font(self, size: int = 14) -> QFont:
        """Create a font for body text.

        Args:
            size: Font size in points.

        Returns:
            Configured QFont instance.
        """
        font = QFont()
        font.setPointSize(size)
        return font

    def create_separator(self) -> QFrame:
        """Create a horizontal separator line.

        Returns:
            QFrame configured as a horizontal line.
        """
        theme = ThemeManager.get_theme()
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Plain)
        separator.setStyleSheet(f"color: {theme.separator_color};")
        separator.setMaximumHeight(1)
        return separator

    def get_theme(self):
        """Get current theme colors for convenience.

        Returns:
            Current ThemeColors instance.
        """
        return ThemeManager.get_theme()
