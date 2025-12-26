"""Sticky note component for displaying notes/memos.

Provides a colorful sticky-note style widget with text content.
"""

from typing import Any, Dict, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


def get_text_color(background_color: str) -> str:
    """Determine appropriate text color based on background brightness.

    Args:
        background_color: Hex color code (e.g., #FFEB3B).

    Returns:
        Text color - either dark or light based on background.
    """
    try:
        # Parse hex color
        color = QColor(background_color)
        # Calculate perceived brightness using standard formula
        brightness = (
            color.red() * 299 + color.green() * 587 + color.blue() * 114
        ) / 1000

        # Return dark text for light backgrounds, light text for dark
        return "#1a1a2e" if brightness > 128 else "#f0f0f0"
    except Exception:
        return "#1a1a2e"  # Default to dark text


# Predefined note colors with labels
NOTE_COLORS = {
    "#FFEB3B": "Yellow",
    "#4CAF50": "Green",
    "#2196F3": "Blue",
    "#F44336": "Red",
    "#E91E63": "Pink",
    "#9C27B0": "Purple",
    "#FF9800": "Orange",
    "#00BCD4": "Cyan",
    "#8BC34A": "Light Green",
    "#FFCDD2": "Light Red",
}


class StickyNote(QFrame):
    """Widget displaying a sticky note/memo.

    Shows note content with a colored background in a sticky-note style.

    Signals:
        clicked: Emitted when the note is clicked (with note_id).
    """

    clicked = Signal(str)  # note_id

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the sticky note.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._note_id: Optional[str] = None
        self._color = "#FFEB3B"
        self._compact = False
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the widget UI."""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(120, 100)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self._apply_style()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Note content
        self._content_label = QLabel()
        self._content_label.setWordWrap(True)
        self._content_label.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
        )
        content_font = QFont()
        content_font.setPointSize(12)
        self._content_label.setFont(content_font)
        layout.addWidget(self._content_label, stretch=1)

        # Created time (small text at bottom)
        self._time_label = QLabel()
        time_font = QFont()
        time_font.setPointSize(8)
        self._time_label.setFont(time_font)
        self._time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self._time_label)

    def _apply_style(self) -> None:
        """Apply styling based on current color."""
        text_color = get_text_color(self._color)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self._color};
                border-radius: 8px;
                border: 1px solid rgba(0, 0, 0, 0.1);
            }}
            QLabel {{
                color: {text_color};
                background-color: transparent;
            }}
        """)

    def set_note(self, note_data: Dict[str, Any]) -> None:
        """Set the note data.

        Args:
            note_data: Note dictionary with id, content, color, created_at.
        """
        self._note_id = note_data.get("id")
        self._color = note_data.get("color", "#FFEB3B")

        # Update styling for new color
        self._apply_style()

        # Set content
        content = note_data.get("content", "")
        self._content_label.setText(content)

        # Set created time
        created_at = note_data.get("created_at")
        if created_at:
            if isinstance(created_at, str):
                # Parse ISO format and format nicely
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                    self._time_label.setText(dt.strftime("%b %d, %H:%M"))
                except ValueError:
                    self._time_label.setText("")
            else:
                # Assume datetime object
                self._time_label.setText(created_at.strftime("%b %d, %H:%M"))
        else:
            self._time_label.setText("")

    def set_color(self, color: str) -> None:
        """Set the sticky note color.

        Args:
            color: Hex color code (e.g., #FFEB3B).
        """
        self._color = color
        self._apply_style()

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        self._compact = compact

        if compact:
            content_font = QFont()
            content_font.setPointSize(10)
            self._content_label.setFont(content_font)

            self.setMinimumSize(100, 80)
        else:
            content_font = QFont()
            content_font.setPointSize(12)
            self._content_label.setFont(content_font)

            self.setMinimumSize(120, 100)

    @property
    def note_id(self) -> Optional[str]:
        """Get the note ID."""
        return self._note_id

    @property
    def color(self) -> str:
        """Get the current color."""
        return self._color

    def mousePressEvent(self, event) -> None:
        """Handle mouse press events.

        Args:
            event: Mouse event.
        """
        if self._note_id:
            self.clicked.emit(self._note_id)
        super().mousePressEvent(event)
