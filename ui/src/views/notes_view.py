"""Notes View screen for displaying and managing notes/memos.

Shows notes in a sticky-note style grid layout with colorful notes.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QWidget,
)

from src.components.sticky_note import StickyNote
from src.services.api_client import APIClient
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class NotesView(BaseView):
    """Notes View screen.

    Displays notes in a sticky-note style grid layout.

    Features:
    - Colorful sticky-note style display
    - Grid layout for multiple notes
    - Automatic data refresh on activation
    - Click handling for notes
    - Theme-aware styling

    Signals:
        data_refreshed: Emitted when data is refreshed.
        note_clicked: Emitted when a note is clicked (with note_id).
    """

    data_refreshed = Signal()
    note_clicked = Signal(str)  # note_id

    # View configuration
    VIEW_NAME = "notes"
    SHOW_NAV_BAR = True

    # Refresh interval in milliseconds (5 minutes)
    REFRESH_INTERVAL_MS = 300000

    # Grid configuration
    COLUMNS = 3  # Number of columns in the grid

    def __init__(
        self,
        api_client: Optional[APIClient] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the Notes View.

        Args:
            api_client: API client for backend communication. If None, creates one.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._api_client = api_client or APIClient()
        self._notes: List[Dict[str, Any]] = []
        self._note_widgets: List[StickyNote] = []
        self._last_fetch_time: Optional[datetime] = None
        self._compact = False

        self._setup_ui()
        self._setup_refresh_timer()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the Notes View UI."""
        theme = ThemeManager.get_theme()

        # Header with title and info
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        self._title_label = QLabel("Notes")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        header_layout.addWidget(self._title_label)

        header_layout.addStretch()

        # Note count
        self._count_label = QLabel("0 notes")
        self._count_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        count_font = QFont()
        count_font.setPointSize(12)
        self._count_label.setFont(count_font)
        header_layout.addWidget(self._count_label)

        # Last updated time
        self._last_updated_label = QLabel()
        self._last_updated_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        updated_font = QFont()
        updated_font.setPointSize(10)
        self._last_updated_label.setFont(updated_font)
        header_layout.addWidget(self._last_updated_label)

        self.content_layout.addLayout(header_layout)

        # Separator
        self.content_layout.addWidget(self.create_separator())
        self.content_layout.addSpacing(12)

        # Scroll area for notes grid
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        self._scroll_area = scroll_area
        self._apply_scroll_style()

        # Container for the notes grid
        self._notes_container = QWidget()
        self._notes_container.setStyleSheet("background-color: transparent;")
        self._notes_grid = QGridLayout(self._notes_container)
        self._notes_grid.setSpacing(12)
        self._notes_grid.setContentsMargins(0, 0, 0, 0)

        scroll_area.setWidget(self._notes_container)
        self.content_layout.addWidget(scroll_area, stretch=1)

        # Empty state label
        self._empty_label = QLabel("No notes yet")
        self._empty_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        empty_font = QFont()
        empty_font.setPointSize(14)
        empty_font.setItalic(True)
        self._empty_label.setFont(empty_font)
        self._empty_label.hide()
        self.content_layout.addWidget(self._empty_label)

    def _apply_scroll_style(self) -> None:
        """Apply theme-aware scroll area styling."""
        theme = ThemeManager.get_theme()

        if ThemeManager.is_dark():
            scrollbar_bg = "rgba(42, 42, 74, 0.5)"
            scrollbar_handle = "rgba(74, 74, 106, 0.8)"
        else:
            scrollbar_bg = "rgba(200, 200, 220, 0.5)"
            scrollbar_handle = "rgba(150, 150, 180, 0.8)"

        self._scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                background-color: {scrollbar_bg};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {scrollbar_handle};
                border-radius: 4px;
                min-height: 20px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._title_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._count_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        self._last_updated_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        self._empty_label.setStyleSheet(
            f"color: {theme.text_muted}; background: transparent;"
        )
        self._apply_scroll_style()

    def _setup_refresh_timer(self) -> None:
        """Set up the periodic refresh timer."""
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(self.REFRESH_INTERVAL_MS)
        self._refresh_timer.timeout.connect(self._refresh_data)

    def on_activated(self) -> None:
        """Handle view activation."""
        logger.debug("NotesView activated")
        self.set_nav_bar_current_view(self.VIEW_NAME)

        # Start refresh timer
        self._refresh_timer.start()

        # Refresh data immediately
        self._refresh_data()

    def on_deactivated(self) -> None:
        """Handle view deactivation."""
        logger.debug("NotesView deactivated")

        # Stop refresh timer to save resources
        self._refresh_timer.stop()

    def _refresh_data(self) -> None:
        """Refresh notes data from the backend."""
        logger.debug("Refreshing Notes View data")
        self._api_client.get_notes_async(
            on_success=self._on_data_received,
            on_error=self._on_data_error,
        )

    def _on_data_received(self, data: Dict[str, Any]) -> None:
        """Handle received data from the backend.

        Args:
            data: Notes response data.
        """
        self._notes = data.get("notes", [])
        logger.debug(f"Received {len(self._notes)} notes")

        # Update the grid
        self._update_notes_grid()

        # Update count label
        count = len(self._notes)
        self._count_label.setText(f"{count} note{'s' if count != 1 else ''}")

        # Update last fetch time
        self._last_fetch_time = datetime.now(timezone.utc)
        self._update_last_updated_label()

        # Show/hide empty state
        self._empty_label.setVisible(count == 0)

        self.data_refreshed.emit()

    def _on_data_error(self, error: str) -> None:
        """Handle data fetch error.

        Args:
            error: Error message.
        """
        logger.error(f"Failed to fetch Notes data: {error}")

    def _update_notes_grid(self) -> None:
        """Update the notes grid with current notes."""
        # Clear existing widgets
        for widget in self._note_widgets:
            widget.clicked.disconnect()
            widget.deleteLater()
        self._note_widgets.clear()

        # Clear the grid layout
        while self._notes_grid.count():
            item = self._notes_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Add notes to grid
        for i, note_data in enumerate(self._notes):
            row = i // self.COLUMNS
            col = i % self.COLUMNS

            note_widget = StickyNote()
            note_widget.set_note(note_data)
            note_widget.set_compact(self._compact)
            note_widget.clicked.connect(self._on_note_clicked)

            self._note_widgets.append(note_widget)
            self._notes_grid.addWidget(note_widget, row, col)

        # Add spacer to push notes to top-left if not filling the grid
        if self._notes:
            last_row = (len(self._notes) - 1) // self.COLUMNS
            # Add stretch at the bottom
            self._notes_grid.setRowStretch(last_row + 1, 1)

    def _on_note_clicked(self, note_id: str) -> None:
        """Handle note click.

        Args:
            note_id: ID of the clicked note.
        """
        logger.debug(f"Note clicked: {note_id}")
        self.note_clicked.emit(note_id)
        self.user_activity.emit()

    def _update_last_updated_label(self) -> None:
        """Update the last updated time label."""
        if self._last_fetch_time is None:
            self._last_updated_label.setText("Never updated")
            return

        now = datetime.now(timezone.utc)
        age = now - self._last_fetch_time
        seconds = int(age.total_seconds())

        if seconds < 60:
            self._last_updated_label.setText("Updated just now")
        elif seconds < 3600:
            minutes = seconds // 60
            self._last_updated_label.setText(f"Updated {minutes}m ago")
        else:
            hours = seconds // 3600
            self._last_updated_label.setText(f"Updated {hours}h ago")

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        self._compact = compact

        for widget in self._note_widgets:
            widget.set_compact(compact)

    def force_refresh(self) -> None:
        """Force an immediate data refresh."""
        self._refresh_data()

    @property
    def notes(self) -> List[Dict[str, Any]]:
        """Get current notes list."""
        return self._notes
