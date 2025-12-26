"""7-day calendar grid component for week view.

Displays a week of events in a grid layout with day headers
and event listings, optimized for no-scroll display.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

logger = logging.getLogger(__name__)


class DayColumn(QFrame):
    """Single day column in the week grid.

    Displays day header and events for that day.
    """

    # Style constants
    HEADER_BG = "#2a2a4a"
    HEADER_TEXT = "#4a90d9"
    TODAY_HEADER_BG = "#4a90d9"
    TODAY_HEADER_TEXT = "#ffffff"
    CONTENT_BG = "#1a1a2e"
    EVENT_BG = "#2a2a3e"
    EVENT_TEXT = "#eaeaea"
    ALL_DAY_BG = "#3a5a7a"

    def __init__(
        self,
        date: str,
        is_today: bool = False,
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the day column.

        Args:
            date: Date string in YYYY-MM-DD format.
            is_today: Whether this is today's column.
            compact: If True, show fewer events.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._date = date
        self._is_today = is_today
        self._compact = compact
        self._events: List[Dict[str, Any]] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the day column UI."""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header with day name and date
        self._header = QFrame()
        header_bg = self.TODAY_HEADER_BG if self._is_today else self.HEADER_BG
        header_text = self.TODAY_HEADER_TEXT if self._is_today else self.HEADER_TEXT
        self._header.setStyleSheet(f"""
            QFrame {{
                background-color: {header_bg};
                border-bottom: 1px solid #3a3a5a;
            }}
        """)

        header_layout = QVBoxLayout(self._header)
        header_layout.setContentsMargins(4, 4, 4, 4)
        header_layout.setSpacing(0)

        # Parse date and format
        try:
            dt = datetime.fromisoformat(self._date)
            day_name = dt.strftime("%a")  # Mon, Tue, etc.
            day_num = dt.strftime("%d")  # Day number
        except ValueError:
            day_name = "???"
            day_num = "??"

        # Day name label
        self._day_name_label = QLabel(day_name)
        day_name_font = QFont()
        day_name_font.setPointSize(10 if self._compact else 12)
        day_name_font.setBold(True)
        self._day_name_label.setFont(day_name_font)
        self._day_name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._day_name_label.setStyleSheet(f"color: {header_text}; background: transparent;")
        header_layout.addWidget(self._day_name_label)

        # Day number label
        self._day_num_label = QLabel(day_num)
        day_num_font = QFont()
        day_num_font.setPointSize(14 if self._compact else 18)
        day_num_font.setBold(True)
        self._day_num_label.setFont(day_num_font)
        self._day_num_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._day_num_label.setStyleSheet(f"color: {header_text}; background: transparent;")
        header_layout.addWidget(self._day_num_label)

        layout.addWidget(self._header)

        # Events container
        self._events_container = QFrame()
        self._events_container.setStyleSheet(f"""
            QFrame {{
                background-color: {self.CONTENT_BG};
            }}
        """)

        self._events_layout = QVBoxLayout(self._events_container)
        self._events_layout.setContentsMargins(2, 4, 2, 4)
        self._events_layout.setSpacing(2)
        self._events_layout.addStretch()

        layout.addWidget(self._events_container, stretch=1)

    def set_events(self, events: List[Dict[str, Any]]) -> None:
        """Set events to display in this day column.

        Args:
            events: List of event dictionaries with title, start_time, all_day.
        """
        self._events = events

        # Clear existing event widgets
        while self._events_layout.count() > 1:  # Keep the stretch
            item = self._events_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add event labels
        max_display = 4 if self._compact else 6
        for i, event in enumerate(events[:max_display]):
            event_label = self._create_event_label(event)
            self._events_layout.insertWidget(i, event_label)

        # Show "+N more" if events exceed display limit
        remaining = len(events) - max_display
        if remaining > 0:
            more_label = QLabel(f"+{remaining} more")
            more_font = QFont()
            more_font.setPointSize(8)
            more_font.setItalic(True)
            more_label.setFont(more_font)
            more_label.setStyleSheet("color: #6a6a8a; background: transparent;")
            more_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._events_layout.insertWidget(max_display, more_label)

    def _create_event_label(self, event: Dict[str, Any]) -> QLabel:
        """Create a label for an event.

        Args:
            event: Event dictionary.

        Returns:
            Configured QLabel.
        """
        title = event.get("title", "Untitled")
        all_day = event.get("all_day", False)

        # Truncate title for compact display
        max_chars = 15 if self._compact else 20
        if len(title) > max_chars:
            title = title[: max_chars - 3] + "..."

        # Format time if not all-day
        if not all_day:
            start_time = event.get("start_time", "")
            try:
                if isinstance(start_time, str):
                    dt = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
                else:
                    dt = start_time
                time_str = dt.strftime("%H:%M")
                title = f"{time_str} {title}"
            except (ValueError, AttributeError):
                pass

        label = QLabel(title)
        label_font = QFont()
        label_font.setPointSize(8 if self._compact else 9)
        label.setFont(label_font)
        label.setWordWrap(True)

        bg_color = self.ALL_DAY_BG if all_day else self.EVENT_BG
        label.setStyleSheet(f"""
            QLabel {{
                background-color: {bg_color};
                color: {self.EVENT_TEXT};
                padding: 2px 4px;
                border-radius: 2px;
            }}
        """)

        return label

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: If True, use compact layout.
        """
        if self._compact != compact:
            self._compact = compact
            self.set_events(self._events)  # Refresh display

    @property
    def date(self) -> str:
        """Get the date for this column."""
        return self._date

    @property
    def is_today(self) -> bool:
        """Check if this is today's column."""
        return self._is_today


class WeekGrid(QWidget):
    """7-day calendar grid widget.

    Displays a week of events in a horizontal grid layout.

    Signals:
        day_clicked: Emitted when a day column is clicked.
    """

    day_clicked = Signal(str)  # Date string (YYYY-MM-DD)

    def __init__(
        self,
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the week grid.

        Args:
            compact: If True, use compact layout.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._compact = compact
        self._day_columns: List[DayColumn] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the week grid UI."""
        self.setStyleSheet("background-color: #1a1a2e;")

        self._grid_layout = QGridLayout(self)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        self._grid_layout.setSpacing(2)

        # Create 7 day columns (will be populated with actual data later)
        for i in range(7):
            # Create placeholder columns - will be replaced when data arrives
            day_column = DayColumn(
                date="2025-01-01",
                is_today=False,
                compact=self._compact,
            )
            self._grid_layout.addWidget(day_column, 0, i)
            self._grid_layout.setColumnStretch(i, 1)
            self._day_columns.append(day_column)

    def set_week_data(self, days: List[Dict[str, Any]]) -> None:
        """Set the week data to display.

        Args:
            days: List of 7 day dictionaries with date, is_today, events.
        """
        if len(days) != 7:
            logger.warning(f"Expected 7 days, got {len(days)}")
            return

        # Clear existing columns
        for col in self._day_columns:
            self._grid_layout.removeWidget(col)
            col.deleteLater()
        self._day_columns.clear()

        # Create new columns with data
        for i, day_data in enumerate(days):
            day_column = DayColumn(
                date=day_data.get("date", ""),
                is_today=day_data.get("is_today", False),
                compact=self._compact,
            )
            day_column.set_events(day_data.get("events", []))

            self._grid_layout.addWidget(day_column, 0, i)
            self._grid_layout.setColumnStretch(i, 1)
            self._day_columns.append(day_column)

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: If True, use compact layout.
        """
        if self._compact != compact:
            self._compact = compact
            for col in self._day_columns:
                col.set_compact(compact)

    def clear(self) -> None:
        """Clear all events from the grid."""
        for col in self._day_columns:
            col.set_events([])
