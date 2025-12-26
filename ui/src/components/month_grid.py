"""Monthly calendar grid component.

Displays a month calendar with event indicator dots
for days that have events.
"""

import logging
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

logger = logging.getLogger(__name__)


class DayCell(QFrame):
    """Single day cell in the month grid.

    Displays day number and event indicator dot.
    """

    # Style constants
    CELL_BG = "#1a1a2e"
    CELL_TEXT = "#eaeaea"
    TODAY_BG = "#4a90d9"
    TODAY_TEXT = "#ffffff"
    OTHER_MONTH_TEXT = "#4a4a6a"
    EVENT_DOT_COLOR = "#7cb342"  # Green dot for events
    MULTI_EVENT_DOT = "#ffa726"  # Orange for multiple events

    clicked = Signal(str)  # Date string

    def __init__(
        self,
        date: str,
        day_of_month: int,
        is_today: bool = False,
        is_current_month: bool = True,
        has_events: bool = False,
        event_count: int = 0,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the day cell.

        Args:
            date: Date string in YYYY-MM-DD format.
            day_of_month: Day number (1-31).
            is_today: Whether this is today.
            is_current_month: Whether this day is in the displayed month.
            has_events: Whether this day has events.
            event_count: Number of events on this day.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._date = date
        self._day_of_month = day_of_month
        self._is_today = is_today
        self._is_current_month = is_current_month
        self._has_events = has_events
        self._event_count = event_count

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the day cell UI."""
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Determine colors based on state
        if self._is_today:
            bg_color = self.TODAY_BG
            text_color = self.TODAY_TEXT
        else:
            bg_color = self.CELL_BG
            text_color = self.CELL_TEXT if self._is_current_month else self.OTHER_MONTH_TEXT

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid #2a2a4a;
                border-radius: 4px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)

        # Day number
        self._day_label = QLabel(str(self._day_of_month))
        day_font = QFont()
        day_font.setPointSize(14)
        day_font.setBold(self._is_today)
        self._day_label.setFont(day_font)
        self._day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._day_label.setStyleSheet(f"color: {text_color}; background: transparent;")
        layout.addWidget(self._day_label)

        # Event indicator dots
        if self._has_events:
            dots_widget = self._create_event_dots()
            layout.addWidget(dots_widget)
        else:
            # Spacer to maintain consistent height
            spacer = QWidget()
            spacer.setFixedHeight(12)
            layout.addWidget(spacer)

    def _create_event_dots(self) -> QWidget:
        """Create event indicator dots.

        Returns:
            Widget containing event dots.
        """
        dots_widget = QWidget()
        dots_layout = QHBoxLayout(dots_widget)
        dots_layout.setContentsMargins(0, 0, 0, 0)
        dots_layout.setSpacing(3)
        dots_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Show up to 3 dots
        num_dots = min(self._event_count, 3)

        for i in range(num_dots):
            dot = QLabel("\u2022")  # Bullet character
            dot_font = QFont()
            dot_font.setPointSize(12)
            dot.setFont(dot_font)

            # Use different color for 3+ events
            dot_color = self.MULTI_EVENT_DOT if self._event_count >= 3 else self.EVENT_DOT_COLOR
            dot.setStyleSheet(f"color: {dot_color}; background: transparent;")
            dots_layout.addWidget(dot)

        return dots_widget

    def mousePressEvent(self, event) -> None:
        """Handle mouse press event."""
        self.clicked.emit(self._date)
        super().mousePressEvent(event)

    @property
    def date(self) -> str:
        """Get the date for this cell."""
        return self._date


class MonthGrid(QWidget):
    """Monthly calendar grid widget.

    Displays a month calendar with weekday headers
    and event indicator dots.

    Signals:
        day_clicked: Emitted when a day cell is clicked.
    """

    day_clicked = Signal(str)  # Date string (YYYY-MM-DD)

    # Weekday headers (Monday first)
    WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the month grid.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._day_cells: List[DayCell] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the month grid UI."""
        self.setStyleSheet("background-color: #1a1a2e;")

        self._grid_layout = QGridLayout(self)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        self._grid_layout.setSpacing(4)

        # Create weekday headers
        for col, day_name in enumerate(self.WEEKDAYS):
            header = QLabel(day_name)
            header_font = QFont()
            header_font.setPointSize(10)
            header_font.setBold(True)
            header.setFont(header_font)
            header.setAlignment(Qt.AlignmentFlag.AlignCenter)

            # Highlight weekend days
            if col >= 5:  # Saturday and Sunday
                header.setStyleSheet("color: #8a8aaa; background: transparent;")
            else:
                header.setStyleSheet("color: #6a6a8a; background: transparent;")

            self._grid_layout.addWidget(header, 0, col)

        # Set column stretches for equal width
        for col in range(7):
            self._grid_layout.setColumnStretch(col, 1)

    def set_month_data(self, weeks: List[Dict[str, Any]]) -> None:
        """Set the month data to display.

        Args:
            weeks: List of week dictionaries, each containing 'days' list.
        """
        # Clear existing day cells
        for cell in self._day_cells:
            self._grid_layout.removeWidget(cell)
            cell.deleteLater()
        self._day_cells.clear()

        # Create new cells
        for row_idx, week in enumerate(weeks):
            days = week.get("days", [])
            for col_idx, day_data in enumerate(days):
                cell = DayCell(
                    date=day_data.get("date", ""),
                    day_of_month=day_data.get("day_of_month", 0),
                    is_today=day_data.get("is_today", False),
                    is_current_month=day_data.get("is_current_month", True),
                    has_events=day_data.get("has_events", False),
                    event_count=day_data.get("event_count", 0),
                )
                cell.clicked.connect(self.day_clicked)

                # Row 0 is headers, so days start at row 1
                self._grid_layout.addWidget(cell, row_idx + 1, col_idx)
                self._day_cells.append(cell)

        # Set row stretches for equal height
        for row in range(1, len(weeks) + 1):
            self._grid_layout.setRowStretch(row, 1)

    def clear(self) -> None:
        """Clear all day cells from the grid."""
        for cell in self._day_cells:
            self._grid_layout.removeWidget(cell)
            cell.deleteLater()
        self._day_cells.clear()
