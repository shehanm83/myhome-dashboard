"""Event list component for displaying calendar events.

Displays a list of today's events with time and title.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class EventItem(QFrame):
    """Single event item display.

    Shows event time and title with appropriate styling.
    """

    # Style constants
    BACKGROUND_COLOR = "#252540"
    BORDER_COLOR = "#4a90d9"
    TEXT_COLOR = "#eaeaea"
    TIME_COLOR = "#a0a0c0"
    ALL_DAY_COLOR = "#6a6a8a"

    def __init__(
        self,
        event_data: Dict[str, Any],
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the event item.

        Args:
            event_data: Event data dictionary with title, start_time, end_time, all_day.
            compact: Whether to use compact display mode.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._event_data = event_data
        self._compact = compact

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the event item UI."""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.BACKGROUND_COLOR};
                border-left: 3px solid {self.BORDER_COLOR};
                border-radius: 4px;
                padding: 8px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        # Time label
        time_label = self._create_time_label()
        layout.addWidget(time_label)

        # Title label
        title_label = self._create_title_label()
        layout.addWidget(title_label, stretch=1)

    def _create_time_label(self) -> QLabel:
        """Create the time display label.

        Returns:
            QLabel with formatted time.
        """
        label = QLabel()
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if self._event_data.get("all_day"):
            label.setText("All Day")
            label.setStyleSheet(f"color: {self.ALL_DAY_COLOR}; font-style: italic;")
        else:
            start_time = self._parse_time(self._event_data.get("start_time", ""))
            if start_time:
                label.setText(start_time.strftime("%H:%M"))
            else:
                label.setText("--:--")
            label.setStyleSheet(f"color: {self.TIME_COLOR};")

        font = QFont()
        font.setPointSize(12 if self._compact else 14)
        font.setBold(True)
        label.setFont(font)
        label.setMinimumWidth(60)

        return label

    def _create_title_label(self) -> QLabel:
        """Create the event title label.

        Returns:
            QLabel with event title.
        """
        label = QLabel()
        title = self._event_data.get("title", "Untitled Event")

        # Truncate if too long
        max_length = 30 if self._compact else 50
        if len(title) > max_length:
            title = title[: max_length - 3] + "..."

        label.setText(title)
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
            # Handle various ISO formats
            time_str = time_str.replace("Z", "+00:00")
            return datetime.fromisoformat(time_str)
        except (ValueError, TypeError):
            return None


class EventList(QWidget):
    """List of calendar events.

    Displays today's events in a scrollable list.

    Signals:
        event_clicked: Emitted when an event is clicked (with event ID).
    """

    event_clicked = Signal(str)

    # Style constants
    BACKGROUND_COLOR = "transparent"
    HEADER_COLOR = "#eaeaea"
    EMPTY_COLOR = "#6a6a8a"

    def __init__(
        self,
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the event list.

        Args:
            compact: Whether to use compact display mode.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._compact = compact
        self._events: List[Dict[str, Any]] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the event list UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Header
        header = QLabel("Today's Events")
        header.setStyleSheet(f"color: {self.HEADER_COLOR};")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header.setFont(header_font)
        layout.addWidget(header)

        # Scroll area for events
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

        # Container for event items
        self._events_container = QWidget()
        self._events_layout = QVBoxLayout(self._events_container)
        self._events_layout.setContentsMargins(0, 4, 0, 4)
        self._events_layout.setSpacing(8)
        self._events_layout.addStretch()

        scroll_area.setWidget(self._events_container)
        layout.addWidget(scroll_area, stretch=1)

        # Empty state label
        self._empty_label = QLabel("No events today")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setStyleSheet(f"color: {self.EMPTY_COLOR}; font-style: italic;")
        self._events_layout.insertWidget(0, self._empty_label)

    def set_events(self, events: List[Dict[str, Any]]) -> None:
        """Set the list of events to display.

        Args:
            events: List of event data dictionaries.
        """
        self._events = events
        self._update_display()

    def _update_display(self) -> None:
        """Update the event list display."""
        # Clear existing items (except stretch)
        while self._events_layout.count() > 1:
            item = self._events_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Show/hide empty label
        if not self._events:
            self._empty_label = QLabel("No events today")
            self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._empty_label.setStyleSheet(f"color: {self.EMPTY_COLOR}; font-style: italic;")
            self._events_layout.insertWidget(0, self._empty_label)
        else:
            # Add event items
            for event_data in self._events:
                event_item = EventItem(event_data, compact=self._compact)
                self._events_layout.insertWidget(
                    self._events_layout.count() - 1, event_item
                )

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        if self._compact != compact:
            self._compact = compact
            self._update_display()
