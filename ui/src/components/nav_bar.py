"""Navigation bar component.

Fixed bottom navigation bar for screen switching.
Touch-friendly buttons for quick access to different views.
"""

import logging
from typing import Dict, List, Optional

from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QWidget,
)

logger = logging.getLogger(__name__)


class NavButton(QPushButton):
    """Touch-friendly navigation button.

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

    def _apply_style(self) -> None:
        """Apply button styling based on active state."""
        if self._is_active:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #4a90d9;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 12px;
                    font-weight: bold;
                }
                QPushButton:pressed {
                    background-color: #3a7bc8;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.1);
                    color: #b0b0b0;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 12px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.15);
                    color: #e0e0e0;
                }
                QPushButton:pressed {
                    background-color: rgba(255, 255, 255, 0.2);
                }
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
    """Fixed bottom navigation bar.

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
    ]

    # Bar styling
    BAR_HEIGHT = 64
    BAR_BACKGROUND = "#1a1a2e"
    BAR_BORDER_COLOR = "#2a2a4e"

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

        self._nav_items = nav_items or self.DEFAULT_NAV_ITEMS
        self._buttons: Dict[str, NavButton] = {}
        self._current_view: Optional[str] = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the navigation bar UI."""
        # Configure container
        self.setFixedHeight(self.BAR_HEIGHT)
        self.setStyleSheet(f"""
            NavigationBar {{
                background-color: {self.BAR_BACKGROUND};
                border-top: 1px solid {self.BAR_BORDER_COLOR};
            }}
        """)

        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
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
