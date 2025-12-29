"""Utilities section component for budget panel.

Displays electricity bill information with latest bill amount
and historical usage chart.
"""

from decimal import Decimal
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from src.components.glass_card import GlassCard
from src.components.mini_chart import MiniSparkline
from src.theme import ThemeManager
from src.utils.formatting import format_sek


class UtilitiesSection(GlassCard):
    """Section displaying electricity bill information.

    Shows:
    - Section title "Utilities"
    - Latest electricity bill amount
    - Month of latest bill
    - Historical usage bar chart (5 months)
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the utilities section.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent, padding=16)

        self._latest_bill = Decimal("0")
        self._latest_month: Optional[str] = None
        self._history: list[dict] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the section UI components."""
        layout = QVBoxLayout(self.content_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        theme = ThemeManager.get_theme()

        # Section title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(8)

        # Icon
        icon_label = QLabel("\u26A1")  # Lightning bolt
        icon_label.setFont(QFont("", 20))
        title_layout.addWidget(icon_label)

        # Title
        title_label = QLabel("Utilities")
        title_label.setFont(QFont("", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {theme.text_primary};")
        title_layout.addWidget(title_label)

        title_layout.addStretch()
        layout.addLayout(title_layout)

        # Latest bill section
        bill_layout = QHBoxLayout()
        bill_layout.setSpacing(8)

        # Bill label
        bill_label = QLabel("Electricity")
        bill_label.setFont(QFont("", 14))
        bill_label.setStyleSheet(f"color: {theme.text_secondary};")
        bill_layout.addWidget(bill_label)

        bill_layout.addStretch()

        # Bill amount
        self._amount_label = QLabel()
        self._amount_label.setFont(QFont("", 16, QFont.Weight.Bold))
        self._amount_label.setStyleSheet(f"color: {theme.text_primary};")
        bill_layout.addWidget(self._amount_label)

        layout.addLayout(bill_layout)

        # Month label
        self._month_label = QLabel()
        self._month_label.setFont(QFont("", 11))
        self._month_label.setStyleSheet(f"color: {theme.text_secondary};")
        self._month_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self._month_label)

        # Sparkline chart for history
        self._sparkline = MiniSparkline(height=48, bar_spacing=6)
        layout.addWidget(self._sparkline)

        # History label
        self._history_label = QLabel("Last 5 months")
        self._history_label.setFont(QFont("", 10))
        self._history_label.setStyleSheet(f"color: {theme.text_secondary};")
        self._history_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._history_label)

        # No data message (hidden by default)
        self._no_data_label = QLabel("No electricity data available")
        self._no_data_label.setFont(QFont("", 12))
        self._no_data_label.setStyleSheet(f"color: {theme.text_secondary};")
        self._no_data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._no_data_label.hide()
        layout.addWidget(self._no_data_label)

    def set_data(
        self,
        latest_bill: Decimal,
        latest_month: Optional[str],
        history: list[dict],
    ) -> None:
        """Set the utilities section data.

        Args:
            latest_bill: Most recent electricity bill amount.
            latest_month: Month of latest bill (YYYY-MM format).
            history: List of historical bills with month and amount.
        """
        self._latest_bill = latest_bill
        self._latest_month = latest_month
        self._history = history

        self._update_display()

    def _update_display(self) -> None:
        """Update the visual display with current data."""
        theme = ThemeManager.get_theme()

        # Check if we have any data
        has_data = self._latest_bill > 0 or len(self._history) > 0

        if not has_data:
            # Show no data message
            self._amount_label.hide()
            self._month_label.hide()
            self._sparkline.hide()
            self._history_label.hide()
            self._no_data_label.show()
            return

        # Hide no data message
        self._no_data_label.hide()

        # Update bill amount
        self._amount_label.setText(format_sek(self._latest_bill))
        self._amount_label.show()

        # Update month label
        if self._latest_month:
            # Parse YYYY-MM format
            try:
                year, month = self._latest_month.split("-")
                month_names = [
                    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
                ]
                month_name = month_names[int(month)]
                self._month_label.setText(f"{month_name} {year}")
                self._month_label.show()
            except (ValueError, IndexError):
                self._month_label.hide()
        else:
            self._month_label.hide()

        # Update sparkline with history
        if self._history:
            # Extract amounts from history
            amounts = [Decimal(str(h.get("amount", 0))) for h in self._history]
            self._sparkline.set_data(amounts)
            self._sparkline.show()

            num_months = len(self._history)
            if num_months == 1:
                self._history_label.setText("1 month")
            else:
                self._history_label.setText(f"Last {num_months} months")
            self._history_label.show()
        else:
            self._sparkline.hide()
            self._history_label.hide()

    @property
    def has_data(self) -> bool:
        """Check if section has data to display."""
        return self._latest_bill > 0 or len(self._history) > 0
