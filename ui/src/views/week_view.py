"""Week view placeholder.

Placeholder for the weekly calendar view.
"""

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidget

from src.views.base_view import BaseView


class WeekView(BaseView):
    """Weekly calendar view placeholder.

    Shows a placeholder until the full week view is implemented.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the week view."""
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the placeholder UI."""
        label = QLabel("Weekly Calendar")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("""
            QLabel {
                font-size: 48px;
                font-weight: bold;
                color: #4a90d9;
            }
        """)
        self._content_layout.addWidget(label)

        subtitle = QLabel("Coming in Phase 7")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("""
            QLabel {
                font-size: 24px;
                color: #888888;
            }
        """)
        self._content_layout.addWidget(subtitle)
