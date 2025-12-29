"""Navigation bar component with glassmorphism styling.

Fixed bottom navigation bar for screen switching.
Touch-friendly buttons for quick access to different views.
"""

import logging
from typing import Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QWidget,
)

from src.theme import ThemeManager

logger = logging.getLogger(__name__)


class NavButton(QPushButton):
    """Touch-friendly navigation button with glass styling.

    Large touch target with icon and optional label.
    """

    # Minimum touch target size (44x44 recommended for accessibility)
    MIN_TOUCH_SIZE = 48

    def __init__(
        self,
        label: str,
        icon_text: str = "",
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize navigation button.

        Args:
            label: Button text label.
            icon_text: Unicode icon or emoji (optional).
            parent: Parent widget.
        """
        super().__init__(parent)

        self._label = label
        self._icon_text = icon_text
        self._is_active = False

        self._setup_ui()

        # Register for theme changes
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up button UI."""
        # Set button text
        display_text = self._label
        if self._icon_text:
            display_text = f"{self._icon_text}\n{self._label}"
        self.setText(display_text)

        # Configure size
        self.setMinimumHeight(self.MIN_TOUCH_SIZE)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        # Configure font
        font = QFont()
        font.setPointSize(10)
        self.setFont(font)

        # Apply default style
        self._apply_style()

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._apply_style()

    def _apply_style(self) -> None:
        """Apply button styling based on active state and theme."""
        theme = ThemeManager.get_theme()

        if self._is_active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {theme.accent_primary};
                    color: {theme.text_inverse};
                    border: none;
                    border-radius: 12px;
                    padding: 8px 12px;
                    font-weight: bold;
                }}
                QPushButton:pressed {{
                    background-color: {theme.accent_secondary};
                }}
            """)
        else:
            if ThemeManager.is_dark():
                self.setStyleSheet(f"""
                    QPushButton {{
                        background-color: rgba(255, 255, 255, 0.08);
                        color: {theme.text_secondary};
                        border: 1px solid rgba(255, 255, 255, 0.1);
                        border-radius: 12px;
                        padding: 8px 12px;
                    }}
                    QPushButton:hover {{
                        background-color: rgba(255, 255, 255, 0.12);
                        color: {theme.text_primary};
                    }}
                    QPushButton:pressed {{
                        background-color: rgba(255, 255, 255, 0.18);
                    }}
                """)
            else:
                self.setStyleSheet(f"""
                    QPushButton {{
                        background-color: rgba(0, 0, 0, 0.05);
                        color: {theme.text_secondary};
                        border: 1px solid rgba(0, 0, 0, 0.08);
                        border-radius: 12px;
                        padding: 8px 12px;
                    }}
                    QPushButton:hover {{
                        background-color: rgba(0, 0, 0, 0.08);
                        color: {theme.text_primary};
                    }}
                    QPushButton:pressed {{
                        background-color: rgba(0, 0, 0, 0.12);
                    }}
                """)

    def set_active(self, active: bool) -> None:
        """Set button active state.

        Args:
            active: True if this is the current view.
        """
        if self._is_active != active:
            self._is_active = active
            self._apply_style()

    @property
    def is_active(self) -> bool:
        """Get button active state."""
        return self._is_active


class NavigationBar(QWidget):
    """Fixed bottom navigation bar with glassmorphism styling.

    Provides touch-friendly buttons for switching between views.
    Designed for always-visible navigation on touchscreen displays.

    Signals:
        navigation_requested: Emitted when a nav button is clicked.
            Contains the view name to navigate to.
    """

    navigation_requested = Signal(str)  # View name

    # Default navigation items
    DEFAULT_NAV_ITEMS = [
        ("clock", "Clock", "🕐"),
        ("today", "Today", "📅"),
        ("week", "Week", "📆"),
        ("month", "Month", "🗓"),
        ("weather", "Weather", "🌤"),
        ("notes", "Notes", "📝"),
        ("budget", "Budget", "💰"),
    ]

    # Bar styling
    BAR_HEIGHT = 72

    def __init__(
        self,
        nav_items: Optional[List[tuple]] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the navigation bar.

        Args:
            nav_items: List of (view_name, label, icon) tuples.
                      If None, uses DEFAULT_NAV_ITEMS.
            parent: Parent widget.
        """
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._nav_items = nav_items or self.DEFAULT_NAV_ITEMS
        self._buttons: Dict[str, NavButton] = {}
        self._current_view: Optional[str] = None

        self._setup_ui()

        # Register for theme changes
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the navigation bar UI."""
        # Configure container
        self.setFixedHeight(self.BAR_HEIGHT)

        # Add subtle shadow at top
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(-4)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)

        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        # Create navigation buttons
        for view_name, label, icon in self._nav_items:
            button = NavButton(label, icon)
            button.clicked.connect(
                lambda checked, vn=view_name: self._on_button_clicked(vn)
            )
            layout.addWidget(button)
            self._buttons[view_name] = button

        logger.debug(f"Navigation bar created with {len(self._buttons)} buttons")

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the glassmorphism background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path (rounded on top only)
        path = QPainterPath()
        radius = 20
        rect = self.rect()

        # Start from bottom-left, go counter-clockwise
        path.moveTo(rect.left(), rect.bottom())
        path.lineTo(rect.left(), rect.top() + radius)
        path.quadTo(rect.left(), rect.top(), rect.left() + radius, rect.top())
        path.lineTo(rect.right() - radius, rect.top())
        path.quadTo(rect.right(), rect.top(), rect.right(), rect.top() + radius)
        path.lineTo(rect.right(), rect.bottom())
        path.closeSubpath()

        # Fill with semi-transparent background
        bg_color = ThemeManager.get_qcolor(theme.nav_background)
        painter.fillPath(path, bg_color)

        # Subtle top border
        border_color = ThemeManager.get_qcolor(theme.glass.border_color)
        painter.setPen(border_color)
        painter.drawLine(
            rect.left() + radius,
            rect.top(),
            rect.right() - radius,
            rect.top()
        )

        painter.end()

    def _on_button_clicked(self, view_name: str) -> None:
        """Handle navigation button click.

        Args:
            view_name: Name of view to navigate to.
        """
        logger.debug(f"Navigation requested: {view_name}")
        self.navigation_requested.emit(view_name)

    def set_current_view(self, view_name: str) -> None:
        """Update which button shows as active.

        Args:
            view_name: Name of the currently active view.
        """
        if self._current_view == view_name:
            return

        self._current_view = view_name

        # Update button states
        for name, button in self._buttons.items():
            button.set_active(name == view_name)

        logger.debug(f"Navigation bar active view: {view_name}")

    def get_button(self, view_name: str) -> Optional[NavButton]:
        """Get a navigation button by view name.

        Args:
            view_name: Name of the view.

        Returns:
            NavButton instance or None if not found.
        """
        return self._buttons.get(view_name)

    def set_button_enabled(self, view_name: str, enabled: bool) -> None:
        """Enable or disable a navigation button.

        Args:
            view_name: Name of the view button to modify.
            enabled: Whether the button should be enabled.
        """
        button = self._buttons.get(view_name)
        if button:
            button.setEnabled(enabled)

    def show_bar(self) -> None:
        """Show the navigation bar."""
        self.setVisible(True)

    def hide_bar(self) -> None:
        """Hide the navigation bar."""
        self.setVisible(False)

    @property
    def current_view(self) -> Optional[str]:
        """Get the current active view name."""
        return self._current_view

    @property
    def view_names(self) -> List[str]:
        """Get list of all view names in the navigation bar."""
        return list(self._buttons.keys())
