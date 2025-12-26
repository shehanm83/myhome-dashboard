"""Status indicator component.

Shows backend connectivity and data staleness status.
"""

from typing import Optional

from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget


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
