"""Reminder list component for displaying active reminders.

Displays a list of reminders with due time and message.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class ReminderItem(QFrame):
    """Single reminder item display.

    Shows reminder due time and message with dismiss button.

    Signals:
        dismiss_clicked: Emitted when dismiss button is clicked.
    """

    dismiss_clicked = Signal(str)  # Reminder ID

    # Style constants
    BACKGROUND_COLOR = "#2a2540"
    BORDER_COLOR_NORMAL = "#9a7ad9"
    BORDER_COLOR_OVERDUE = "#d94a4a"
    TEXT_COLOR = "#eaeaea"
    DUE_COLOR_NORMAL = "#a0a0c0"
    DUE_COLOR_OVERDUE = "#ff6666"

    def __init__(
        self,
        reminder_data: Dict[str, Any],
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the reminder item.

        Args:
            reminder_data: Reminder data dictionary with id, message, due_at, is_active.
            compact: Whether to use compact display mode.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._reminder_data = reminder_data
        self._compact = compact
        self._is_overdue = self._check_overdue()

        self._setup_ui()

    def _check_overdue(self) -> bool:
        """Check if the reminder is overdue.

        Returns:
            True if due_at is in the past.
        """
        due_at = self._parse_time(self._reminder_data.get("due_at", ""))
        if due_at:
            now = datetime.now(timezone.utc)
            return due_at < now
        return False

    def _setup_ui(self) -> None:
        """Set up the reminder item UI."""
        border_color = (
            self.BORDER_COLOR_OVERDUE if self._is_overdue else self.BORDER_COLOR_NORMAL
        )

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.BACKGROUND_COLOR};
                border-left: 3px solid {border_color};
                border-radius: 4px;
                padding: 8px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        # Due time label
        due_label = self._create_due_label()
        layout.addWidget(due_label)

        # Message label
        message_label = self._create_message_label()
        layout.addWidget(message_label, stretch=1)

    def _create_due_label(self) -> QLabel:
        """Create the due time display label.

        Returns:
            QLabel with formatted due time.
        """
        label = QLabel()
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        due_at = self._parse_time(self._reminder_data.get("due_at", ""))
        if due_at:
            # Format relative to now
            now = datetime.now(timezone.utc)
            diff = due_at - now

            if self._is_overdue:
                # Show how long ago
                minutes = abs(int(diff.total_seconds() / 60))
                if minutes < 60:
                    label.setText(f"-{minutes}m")
                else:
                    hours = minutes // 60
                    label.setText(f"-{hours}h")
            else:
                # Show time remaining or absolute time
                minutes = int(diff.total_seconds() / 60)
                if minutes < 60:
                    label.setText(f"{minutes}m")
                elif minutes < 1440:  # Less than 24 hours
                    hours = minutes // 60
                    label.setText(f"{hours}h")
                else:
                    # Show absolute time
                    label.setText(due_at.strftime("%H:%M"))
        else:
            label.setText("--:--")

        due_color = self.DUE_COLOR_OVERDUE if self._is_overdue else self.DUE_COLOR_NORMAL
        label.setStyleSheet(f"color: {due_color};")

        font = QFont()
        font.setPointSize(12 if self._compact else 14)
        font.setBold(True)
        label.setFont(font)
        label.setMinimumWidth(50)

        return label

    def _create_message_label(self) -> QLabel:
        """Create the reminder message label.

        Returns:
            QLabel with reminder message.
        """
        label = QLabel()
        message = self._reminder_data.get("message", "")

        # Truncate if too long
        max_length = 25 if self._compact else 40
        if len(message) > max_length:
            message = message[: max_length - 3] + "..."

        label.setText(message)
        label.setStyleSheet(f"color: {self.TEXT_COLOR};")

        font = QFont()
        font.setPointSize(12 if self._compact else 14)
        label.setFont(font)

        return label

    def _parse_time(self, time_str: str) -> Optional[datetime]:
        """Parse ISO format time string.

        Args:
            time_str: ISO format datetime string.

        Returns:
            Parsed datetime or None.
        """
        if not time_str:
            return None

        try:
            time_str = time_str.replace("Z", "+00:00")
            return datetime.fromisoformat(time_str)
        except (ValueError, TypeError):
            return None


class ReminderList(QWidget):
    """List of active reminders.

    Displays reminders in a scrollable list.

    Signals:
        reminder_dismissed: Emitted when a reminder is dismissed.
    """

    reminder_dismissed = Signal(str)  # Reminder ID

    # Style constants
    HEADER_COLOR = "#eaeaea"
    EMPTY_COLOR = "#6a6a8a"

    def __init__(
        self,
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the reminder list.

        Args:
            compact: Whether to use compact display mode.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._compact = compact
        self._reminders: List[Dict[str, Any]] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the reminder list UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Header
        header = QLabel("Reminders")
        header.setStyleSheet(f"color: {self.HEADER_COLOR};")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header.setFont(header_font)
        layout.addWidget(header)

        # Scroll area for reminders
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #1a1a2e;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #4a4a6a;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        # Container for reminder items
        self._reminders_container = QWidget()
        self._reminders_layout = QVBoxLayout(self._reminders_container)
        self._reminders_layout.setContentsMargins(0, 4, 0, 4)
        self._reminders_layout.setSpacing(8)
        self._reminders_layout.addStretch()

        scroll_area.setWidget(self._reminders_container)
        layout.addWidget(scroll_area, stretch=1)

        # Empty state label
        self._empty_label = QLabel("No active reminders")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setStyleSheet(f"color: {self.EMPTY_COLOR}; font-style: italic;")
        self._reminders_layout.insertWidget(0, self._empty_label)

    def set_reminders(self, reminders: List[Dict[str, Any]]) -> None:
        """Set the list of reminders to display.

        Args:
            reminders: List of reminder data dictionaries.
        """
        self._reminders = reminders
        self._update_display()

    def _update_display(self) -> None:
        """Update the reminder list display."""
        # Clear existing items (except stretch)
        while self._reminders_layout.count() > 1:
            item = self._reminders_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Show/hide empty label
        if not self._reminders:
            self._empty_label = QLabel("No active reminders")
            self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._empty_label.setStyleSheet(f"color: {self.EMPTY_COLOR}; font-style: italic;")
            self._reminders_layout.insertWidget(0, self._empty_label)
        else:
            # Add reminder items
            for reminder_data in self._reminders:
                reminder_item = ReminderItem(reminder_data, compact=self._compact)
                self._reminders_layout.insertWidget(
                    self._reminders_layout.count() - 1, reminder_item
                )

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        if self._compact != compact:
            self._compact = compact
            self._update_display()
