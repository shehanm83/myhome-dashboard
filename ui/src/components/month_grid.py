"""Monthly calendar grid component with glassmorphism styling.

Displays a month calendar with event indicator dots
for days that have events, with theme-aware styling.
"""

import logging
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from src.theme import ThemeManager

logger = logging.getLogger(__name__)


class DayCell(QWidget):
    """Single day cell in the month grid with glassmorphism styling.

    Displays day number and event indicator dot.
    """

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
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._date = date
        self._day_of_month = day_of_month
        self._is_today = is_today
        self._is_current_month = is_current_month
        self._has_events = has_events
        self._event_count = event_count

        self._setup_ui()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the day cell UI."""
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)

        # Day number
        self._day_label = QLabel(str(self._day_of_month))
        day_font = QFont("Segoe UI", 14)
        day_font.setBold(self._is_today)
        self._day_label.setFont(day_font)
        self._day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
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

        self._apply_theme()

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._apply_theme()
        self.update()

    def _apply_theme(self) -> None:
        """Apply current theme colors."""
        theme = ThemeManager.get_theme()

        # Determine text color based on state
        if self._is_today:
            text_color = theme.text_inverse
        elif self._is_current_month:
            text_color = theme.text_primary
        else:
            text_color = theme.text_muted

        self._day_label.setStyleSheet(f"color: {text_color}; background: transparent;")

    def _create_event_dots(self) -> QWidget:
        """Create event indicator dots.

        Returns:
            Widget containing event dots.
        """
        theme = ThemeManager.get_theme()
        dots_widget = QWidget()
        dots_layout = QHBoxLayout(dots_widget)
        dots_layout.setContentsMargins(0, 0, 0, 0)
        dots_layout.setSpacing(3)
        dots_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Show up to 3 dots
        num_dots = min(self._event_count, 3)

        for i in range(num_dots):
            dot = QLabel("\u2022")  # Bullet character
            dot_font = QFont("Segoe UI", 12)
            dot.setFont(dot_font)

            # Use accent color for events, different shade for many
            dot_color = theme.accent_warning if self._event_count >= 3 else theme.accent_success
            dot.setStyleSheet(f"color: {dot_color}; background: transparent;")
            dots_layout.addWidget(dot)

        return dots_widget

    def paintEvent(self, event) -> None:
        """Paint the glassmorphism background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 8, 8)

        # Fill with glass color
        bg_color = QColor(theme.glass.background_color)
        if self._is_today:
            # Today gets accent color background
            bg_color = ThemeManager.get_qcolor(theme.accent_primary)
            bg_color.setAlpha(200)
        else:
            bg_color.setAlpha(max(50, theme.glass.background_opacity - 50))

        painter.fillPath(path, bg_color)

        # Border
        border_color = ThemeManager.get_qcolor(theme.glass.border_color)
        if self._is_today:
            border_color = ThemeManager.get_qcolor(theme.accent_primary)
        painter.setPen(border_color)
        painter.drawPath(path)

        painter.end()

    def mousePressEvent(self, event) -> None:
        """Handle mouse press event."""
        self.clicked.emit(self._date)
        super().mousePressEvent(event)

    @property
    def date(self) -> str:
        """Get the date for this cell."""
        return self._date


class MonthGrid(QWidget):
    """Monthly calendar grid widget with glassmorphism styling.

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
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._day_cells: List[DayCell] = []
        self._header_labels: List[QLabel] = []

        self._setup_ui()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the month grid UI."""
        theme = ThemeManager.get_theme()

        self._grid_layout = QGridLayout(self)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        self._grid_layout.setSpacing(4)

        # Create weekday headers
        for col, day_name in enumerate(self.WEEKDAYS):
            header = QLabel(day_name)
            header_font = QFont("Segoe UI", 11)
            header_font.setBold(True)
            header.setFont(header_font)
            header.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._header_labels.append(header)
            self._grid_layout.addWidget(header, 0, col)

        self._apply_header_theme()

        # Set column stretches for equal width
        for col in range(7):
            self._grid_layout.setColumnStretch(col, 1)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._apply_header_theme()

    def _apply_header_theme(self) -> None:
        """Apply theme to weekday headers."""
        theme = ThemeManager.get_theme()

        for col, header in enumerate(self._header_labels):
            # Highlight weekend days
            if col >= 5:  # Saturday and Sunday
                header.setStyleSheet(f"color: {theme.accent_primary}; background: transparent;")
            else:
                header.setStyleSheet(f"color: {theme.text_secondary}; background: transparent;")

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
