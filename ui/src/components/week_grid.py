"""7-day calendar grid component for week view.

Displays a week of events in a grid layout with day headers
and event listings, optimized for no-scroll display.
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from src.theme import ThemeManager

logger = logging.getLogger(__name__)


class DayColumn(QWidget):
    """Single day column in the week grid.

    Displays day header and events for that day with glassmorphism styling.
    """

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
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._date = date
        self._is_today = is_today
        self._compact = compact
        self._events: List[Dict[str, Any]] = []

        self._setup_ui()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the day column UI."""
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        theme = ThemeManager.get_theme()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # Header with day name and date
        self._header_widget = QWidget()
        header_layout = QVBoxLayout(self._header_widget)
        header_layout.setContentsMargins(8, 8, 8, 8)
        header_layout.setSpacing(2)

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
        day_name_font = QFont("Segoe UI", 11 if self._compact else 13)
        day_name_font.setBold(True)
        self._day_name_label.setFont(day_name_font)
        self._day_name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(self._day_name_label)

        # Day number label
        self._day_num_label = QLabel(day_num)
        day_num_font = QFont("Segoe UI", 16 if self._compact else 20)
        day_num_font.setBold(True)
        self._day_num_label.setFont(day_num_font)
        self._day_num_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(self._day_num_label)

        layout.addWidget(self._header_widget)

        # Events container
        self._events_container = QWidget()
        self._events_layout = QVBoxLayout(self._events_container)
        self._events_layout.setContentsMargins(4, 8, 4, 8)
        self._events_layout.setSpacing(4)
        self._events_layout.addStretch()

        layout.addWidget(self._events_container, stretch=1)

        self._apply_theme()

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._apply_theme()
        self.update()

    def _apply_theme(self) -> None:
        """Apply current theme colors."""
        theme = ThemeManager.get_theme()

        if self._is_today:
            header_color = theme.accent_primary
            text_color = theme.text_inverse
        else:
            header_color = theme.text_primary
            text_color = theme.text_primary if ThemeManager.is_dark() else theme.text_secondary

        self._day_name_label.setStyleSheet(
            f"color: {header_color if self._is_today else theme.accent_primary}; background: transparent;"
        )
        self._day_num_label.setStyleSheet(
            f"color: {text_color}; background: transparent;"
        )

    def paintEvent(self, event) -> None:
        """Paint the glassmorphism background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 12, 12)

        # Fill with glass color
        bg_color = QColor(theme.glass.background_color)
        if self._is_today:
            bg_color.setAlpha(min(255, theme.glass.background_opacity + 40))
        else:
            bg_color.setAlpha(max(60, theme.glass.background_opacity - 40))
        painter.fillPath(path, bg_color)

        # Border
        border_color = ThemeManager.get_qcolor(theme.glass.border_color)
        if self._is_today:
            border_color = ThemeManager.get_qcolor(theme.accent_primary)
            border_color.setAlpha(150)
        painter.setPen(border_color)
        painter.drawPath(path)

        painter.end()

    def set_events(self, events: List[Dict[str, Any]]) -> None:
        """Set events to display in this day column."""
        self._events = events
        theme = ThemeManager.get_theme()

        # Clear existing event widgets
        while self._events_layout.count() > 1:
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
            more_font = QFont("Segoe UI", 9)
            more_font.setItalic(True)
            more_label.setFont(more_font)
            more_label.setStyleSheet(f"color: {theme.text_muted}; background: transparent;")
            more_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._events_layout.insertWidget(max_display, more_label)

    def _create_event_label(self, event: Dict[str, Any]) -> QLabel:
        """Create a label for an event."""
        theme = ThemeManager.get_theme()
        title = event.get("title", "Untitled")
        all_day = event.get("all_day", False)

        max_chars = 15 if self._compact else 20
        if len(title) > max_chars:
            title = title[: max_chars - 3] + "..."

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
        label_font = QFont("Segoe UI", 9 if self._compact else 10)
        label.setFont(label_font)
        label.setWordWrap(True)

        if all_day:
            bg_color = theme.accent_primary
        else:
            bg_color = theme.accent_secondary if ThemeManager.is_dark() else "#e8e0f0"

        label.setStyleSheet(f"""
            QLabel {{
                background-color: {bg_color};
                color: {theme.text_inverse if all_day else theme.text_primary};
                padding: 4px 6px;
                border-radius: 4px;
            }}
        """)

        return label

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode."""
        if self._compact != compact:
            self._compact = compact
            self.set_events(self._events)

    @property
    def date(self) -> str:
        return self._date

    @property
    def is_today(self) -> bool:
        return self._is_today


class WeekGrid(QWidget):
    """7-day calendar grid widget with glassmorphism styling."""

    day_clicked = Signal(str)

    def __init__(
        self,
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._compact = compact
        self._day_columns: List[DayColumn] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the week grid UI."""
        self._grid_layout = QGridLayout(self)
        self._grid_layout.setContentsMargins(0, 0, 0, 0)
        self._grid_layout.setSpacing(8)

        for i in range(7):
            day_column = DayColumn(
                date="2025-01-01",
                is_today=False,
                compact=self._compact,
            )
            self._grid_layout.addWidget(day_column, 0, i)
            self._grid_layout.setColumnStretch(i, 1)
            self._day_columns.append(day_column)

    def set_week_data(self, days: List[Dict[str, Any]]) -> None:
        """Set the week data to display."""
        if len(days) != 7:
            logger.warning(f"Expected 7 days, got {len(days)}")
            return

        for col in self._day_columns:
            self._grid_layout.removeWidget(col)
            col.deleteLater()
        self._day_columns.clear()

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
        """Set compact display mode."""
        if self._compact != compact:
            self._compact = compact
            for col in self._day_columns:
                col.set_compact(compact)

    def clear(self) -> None:
        """Clear all events from the grid."""
        for col in self._day_columns:
            col.set_events([])
