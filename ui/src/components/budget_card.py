"""Budget category card component.

Displays a single budget category with allocation, spent amount,
and visual progress bar.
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
from src.components.progress_bar import ThemedProgressBar
from src.theme import ThemeManager
from src.utils.formatting import format_sek


class BudgetCard(GlassCard):
    """Card displaying a budget category summary.

    Shows:
    - Category icon and name
    - Allocation and spent amounts
    - Progress bar with color coding
    - Overspent indicator when >100%
    """

    # Icon mapping for category icons
    ICON_MAP = {
        "cart": "\U0001F6D2",  # Shopping cart
        "film": "\U0001F3AC",  # Clapper board
        "utensils": "\U0001F37D",  # Fork and knife with plate
    }

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the budget card.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent, padding=16)

        self._category_name = ""
        self._display_name = ""
        self._icon = ""
        self._allocation = Decimal("0")
        self._spent = Decimal("0")
        self._history: list[Decimal] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the card UI components."""
        layout = QVBoxLayout(self.content_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        theme = ThemeManager.get_theme()

        # Header row: Icon + Name + Amounts
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        # Icon label
        self._icon_label = QLabel()
        self._icon_label.setFont(QFont("", 24))
        self._icon_label.setFixedWidth(40)
        header_layout.addWidget(self._icon_label)

        # Category name
        self._name_label = QLabel()
        self._name_label.setFont(QFont("", 16, QFont.Weight.Bold))
        self._name_label.setStyleSheet(f"color: {theme.text_primary};")
        header_layout.addWidget(self._name_label, stretch=1)

        layout.addLayout(header_layout)

        # Amounts row: Spent / Allocation
        amounts_layout = QHBoxLayout()
        amounts_layout.setSpacing(4)

        self._spent_label = QLabel()
        self._spent_label.setFont(QFont("", 14))
        self._spent_label.setStyleSheet(f"color: {theme.text_primary};")
        amounts_layout.addWidget(self._spent_label)

        separator = QLabel("/")
        separator.setFont(QFont("", 14))
        separator.setStyleSheet(f"color: {theme.text_secondary};")
        amounts_layout.addWidget(separator)

        self._allocation_label = QLabel()
        self._allocation_label.setFont(QFont("", 14))
        self._allocation_label.setStyleSheet(f"color: {theme.text_secondary};")
        amounts_layout.addWidget(self._allocation_label)

        amounts_layout.addStretch()

        # Overspent indicator (hidden by default)
        self._overspent_label = QLabel()
        self._overspent_label.setFont(QFont("", 12, QFont.Weight.Bold))
        self._overspent_label.setStyleSheet("color: #9c27b0;")  # Purple
        self._overspent_label.hide()
        amounts_layout.addWidget(self._overspent_label)

        layout.addLayout(amounts_layout)

        # Progress bar
        self._progress_bar = ThemedProgressBar()
        layout.addWidget(self._progress_bar)

        # Mini sparkline chart for trend display
        self._sparkline = MiniSparkline(height=32)
        layout.addWidget(self._sparkline)

        # Trend label
        self._trend_label = QLabel("Last 5 months")
        self._trend_label.setFont(QFont("", 9))
        self._trend_label.setStyleSheet(f"color: {theme.text_secondary};")
        self._trend_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._trend_label)

    def set_data(
        self,
        name: str,
        display_name: str,
        icon: str,
        allocation: Decimal,
        spent: Decimal,
        history: Optional[list[Decimal]] = None,
    ) -> None:
        """Set the card data.

        Args:
            name: Internal category name.
            display_name: Display name for the category.
            icon: Icon identifier.
            allocation: Monthly allocation in SEK.
            spent: Amount spent in SEK.
            history: Optional list of historical spending amounts.
        """
        self._category_name = name
        self._display_name = display_name
        self._icon = icon
        self._allocation = allocation
        self._spent = spent
        self._history = history or []

        self._update_display()

    def _update_display(self) -> None:
        """Update the visual display with current data."""
        theme = ThemeManager.get_theme()

        # Update icon
        icon_char = self.ICON_MAP.get(self._icon, "\U0001F4B0")  # Default: money bag
        self._icon_label.setText(icon_char)

        # Update name
        self._name_label.setText(self._display_name)

        # Update amounts
        self._spent_label.setText(format_sek(self._spent))
        self._allocation_label.setText(format_sek(self._allocation))

        # Update progress bar
        self._progress_bar.set_values(self._spent, self._allocation)

        # Show/hide overspent indicator
        if self._progress_bar.is_overspent:
            overspent = self._progress_bar.get_overspent_amount()
            self._overspent_label.setText(f"+{format_sek(overspent)}")
            self._overspent_label.show()
        else:
            self._overspent_label.hide()

        # Update sparkline with history data
        if self._history and len(self._history) >= 2:
            self._sparkline.set_data(self._history)
            self._sparkline.show()
            num_months = len(self._history)
            if num_months == 1:
                self._trend_label.setText("1 month")
            else:
                self._trend_label.setText(f"Last {num_months} months")
            self._trend_label.show()
        elif self._history and len(self._history) == 1:
            # Only 1 month of data
            self._sparkline.set_data(self._history)
            self._sparkline.show()
            self._trend_label.setText("1 month")
            self._trend_label.show()
        else:
            # No history data
            self._sparkline.hide()
            self._trend_label.hide()

    @property
    def sparkline(self) -> MiniSparkline:
        """Get the sparkline chart widget.

        Returns:
            MiniSparkline widget.
        """
        return self._sparkline

    @property
    def history(self) -> list[Decimal]:
        """Get the spending history data.

        Returns:
            List of historical spending amounts.
        """
        return self._history
