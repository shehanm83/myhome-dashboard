"""Status indicator component.

Shows backend connectivity and data staleness status.
Provides visibility across all views with compact and expanded modes.
"""

import logging
from typing import Optional

from PySide6.QtCore import Qt, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

logger = logging.getLogger(__name__)


class StatusDot(QWidget):
    """Small circular status indicator dot."""

    # Status colors
    COLOR_OK = QColor("#4caf50")  # Green
    COLOR_WARNING = QColor("#ff9800")  # Orange
    COLOR_ERROR = QColor("#f44336")  # Red
    COLOR_UNKNOWN = QColor("#9e9e9e")  # Gray

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the status dot.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)

        self._color = self.COLOR_UNKNOWN
        self._size = 12

        self.setFixedSize(self._size, self._size)

    def paintEvent(self, _event) -> None:
        """Paint the status dot."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw filled circle
        painter.setBrush(self._color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(1, 1, self._size - 2, self._size - 2)

    def set_status(self, status: str) -> None:
        """Set the status indicator.

        Args:
            status: One of 'ok', 'warning', 'error', 'unknown'.
        """
        color_map = {
            "ok": self.COLOR_OK,
            "warning": self.COLOR_WARNING,
            "error": self.COLOR_ERROR,
            "unknown": self.COLOR_UNKNOWN,
        }
        self._color = color_map.get(status, self.COLOR_UNKNOWN)
        self.update()

    def set_color(self, color: QColor) -> None:
        """Set a custom color.

        Args:
            color: QColor to use.
        """
        self._color = color
        self.update()


class StatusIndicator(QWidget):
    """Backend status indicator component.

    Shows connectivity status and optionally data staleness.

    Signals:
        clicked: Emitted when the indicator is clicked.
    """

    clicked = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the status indicator.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)

        self._is_connected = False
        self._is_stale = False

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI components."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(6)

        # Status dot
        self._dot = StatusDot()
        layout.addWidget(self._dot)

        # Status text
        self._label = QLabel("Connecting...")
        self._label.setStyleSheet("""
            QLabel {
                color: #9e9e9e;
                font-size: 11px;
            }
        """)
        layout.addWidget(self._label)

        # Initial state
        self._update_display()

        # Make clickable
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event) -> None:
        """Handle mouse press."""
        self.clicked.emit()
        super().mousePressEvent(event)

    def _update_display(self) -> None:
        """Update the visual display based on current state."""
        if self._is_connected:
            if self._is_stale:
                self._dot.set_status("warning")
                self._label.setText("Stale")
                self._label.setStyleSheet("QLabel { color: #ff9800; font-size: 11px; }")
            else:
                self._dot.set_status("ok")
                self._label.setText("Connected")
                self._label.setStyleSheet("QLabel { color: #4caf50; font-size: 11px; }")
        else:
            self._dot.set_status("error")
            self._label.setText("Offline")
            self._label.setStyleSheet("QLabel { color: #f44336; font-size: 11px; }")

    @Slot(bool)
    def set_connected(self, connected: bool) -> None:
        """Set the connection status.

        Args:
            connected: True if backend is reachable.
        """
        self._is_connected = connected
        self._update_display()

    @Slot(bool)
    def set_stale(self, stale: bool) -> None:
        """Set the data staleness status.

        Args:
            stale: True if data is stale.
        """
        self._is_stale = stale
        self._update_display()

    @property
    def is_connected(self) -> bool:
        """Get current connection status."""
        return self._is_connected

    @property
    def is_stale(self) -> bool:
        """Get current staleness status."""
        return self._is_stale

    def set_custom_status(self, text: str, status: str) -> None:
        """Set a custom status message.

        Args:
            text: Status text to display.
            status: Status type ('ok', 'warning', 'error', 'unknown').
        """
        self._dot.set_status(status)
        self._label.setText(text)

        color_map = {
            "ok": "#4caf50",
            "warning": "#ff9800",
            "error": "#f44336",
            "unknown": "#9e9e9e",
        }
        color = color_map.get(status, "#9e9e9e")
        self._label.setStyleSheet(f"QLabel {{ color: {color}; font-size: 11px; }}")


class GlobalStatusIndicator(QWidget):
    """Global status indicator that can be overlaid on any view.

    Provides a compact indicator that shows backend connectivity
    and data staleness across all views. Can be minimized to just
    a dot or expanded to show more detail.

    Signals:
        status_changed: Emitted when overall status changes.
    """

    status_changed = Signal(str)  # 'ok', 'warning', 'error'

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the global status indicator.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)

        self._is_connected = False
        self._stale_data_types: set = set()
        self._is_expanded = False

        self._setup_ui()

        # Auto-collapse timer
        self._collapse_timer = QTimer(self)
        self._collapse_timer.timeout.connect(self._collapse)
        self._collapse_timer.setSingleShot(True)

    def _setup_ui(self) -> None:
        """Set up the UI components."""
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(26, 26, 46, 0.9);
                border-radius: 8px;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        # Status dot
        self._dot = StatusDot()
        layout.addWidget(self._dot)

        # Status text (hidden by default)
        self._label = QLabel("Connected")
        self._label.setStyleSheet("""
            QLabel {
                color: #4caf50;
                font-size: 11px;
            }
        """)
        self._label.hide()
        layout.addWidget(self._label)

        # Initial state
        self._update_display()

        # Make clickable
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Set fixed size for dot-only mode
        self.setFixedHeight(24)

    def mousePressEvent(self, event) -> None:
        """Handle mouse press to toggle expanded mode."""
        self._toggle_expanded()
        super().mousePressEvent(event)

    def _toggle_expanded(self) -> None:
        """Toggle between compact and expanded mode."""
        if self._is_expanded:
            self._collapse()
        else:
            self._expand()

    def _expand(self) -> None:
        """Expand to show status text."""
        self._is_expanded = True
        self._label.show()
        self.adjustSize()

        # Auto-collapse after 5 seconds
        self._collapse_timer.start(5000)

    def _collapse(self) -> None:
        """Collapse to dot-only mode."""
        self._is_expanded = False
        self._label.hide()
        self.adjustSize()
        self._collapse_timer.stop()

    def _update_display(self) -> None:
        """Update the visual display based on current state."""
        if not self._is_connected:
            self._dot.set_status("error")
            self._label.setText("Offline")
            self._label.setStyleSheet("QLabel { color: #f44336; font-size: 11px; }")
            status = "error"
        elif self._stale_data_types:
            self._dot.set_status("warning")
            stale_count = len(self._stale_data_types)
            self._label.setText(f"Stale ({stale_count})")
            self._label.setStyleSheet("QLabel { color: #ff9800; font-size: 11px; }")
            status = "warning"
        else:
            self._dot.set_status("ok")
            self._label.setText("Connected")
            self._label.setStyleSheet("QLabel { color: #4caf50; font-size: 11px; }")
            status = "ok"

        self.status_changed.emit(status)

    @Slot(bool)
    def set_connected(self, connected: bool) -> None:
        """Set the connection status.

        Args:
            connected: True if backend is reachable.
        """
        if self._is_connected != connected:
            self._is_connected = connected
            self._update_display()

            # Auto-expand on status change
            if not connected:
                self._expand()

            logger.debug(f"Global status: connected={connected}")

    def add_stale_data(self, data_type: str) -> None:
        """Mark a data type as stale.

        Args:
            data_type: Type of data that is stale.
        """
        if data_type not in self._stale_data_types:
            self._stale_data_types.add(data_type)
            self._update_display()

    def remove_stale_data(self, data_type: str) -> None:
        """Mark a data type as fresh.

        Args:
            data_type: Type of data that is now fresh.
        """
        if data_type in self._stale_data_types:
            self._stale_data_types.remove(data_type)
            self._update_display()

    def clear_stale_data(self) -> None:
        """Clear all stale data markers."""
        self._stale_data_types.clear()
        self._update_display()

    @property
    def is_connected(self) -> bool:
        """Get current connection status."""
        return self._is_connected

    @property
    def has_stale_data(self) -> bool:
        """Check if any data is stale."""
        return len(self._stale_data_types) > 0

    @property
    def stale_data_types(self) -> set:
        """Get the set of stale data types."""
        return self._stale_data_types.copy()
