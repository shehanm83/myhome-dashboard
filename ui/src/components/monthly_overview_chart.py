"""Monthly overview chart component for budget panel.

Displays a stacked/grouped bar chart showing all categories
spending for the last several months.
"""

from decimal import Decimal
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from src.components.glass_card import GlassCard
from src.theme import ThemeManager


class MonthlyOverviewChart(QWidget):
    """Grouped bar chart showing monthly spending by category.

    Displays stacked or grouped bars for each month with color-coded
    categories (grocery=green, entertainment=blue, eat_out=orange).
    """

    # Category colors
    CATEGORY_COLORS = {
        "grocery": "#4caf50",      # Green
        "entertainment": "#2196f3", # Blue
        "eat_out": "#ff9800",       # Orange
    }

    # Chart dimensions
    DEFAULT_HEIGHT = 120
    BAR_GROUP_SPACING = 12
    BAR_WIDTH = 8
    BAR_SPACING = 2

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        height: int = DEFAULT_HEIGHT,
        stacked: bool = False,
    ) -> None:
        """Initialize the monthly overview chart.

        Args:
            parent: Parent widget.
            height: Height of the chart in pixels.
            stacked: If True, stack bars; if False, group side by side.
        """
        super().__init__(parent)

        self._data: list[dict] = []
        self._height = height
        self._stacked = stacked

        self.setMinimumHeight(height)
        self.setMaximumHeight(height)

    def set_data(self, monthly_totals: list[dict]) -> None:
        """Set the chart data.

        Args:
            monthly_totals: List of monthly totals with category breakdowns.
                Each dict should have: month, grocery, entertainment, eat_out, total
        """
        self._data = monthly_totals
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the chart."""
        if not self._data:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        theme = ThemeManager.get_theme()

        width = self.width()
        height = self.height()
        num_months = len(self._data)

        if num_months == 0:
            painter.end()
            return

        # Find max total for scaling
        max_total = max(
            float(m.get("total", 0)) for m in self._data
        ) if self._data else 1
        if max_total <= 0:
            max_total = 1

        # Calculate layout
        chart_height = height - 20  # Leave room for month labels
        categories = ["grocery", "entertainment", "eat_out"]

        if self._stacked:
            # Stacked bar layout
            bar_width = min(30, (width - (num_months - 1) * self.BAR_GROUP_SPACING) // num_months)
            total_width = num_months * bar_width + (num_months - 1) * self.BAR_GROUP_SPACING
            start_x = (width - total_width) // 2

            for i, month_data in enumerate(self._data):
                x = start_x + i * (bar_width + self.BAR_GROUP_SPACING)
                y_offset = chart_height

                for category in categories:
                    value = float(month_data.get(category, 0))
                    bar_height = int((value / max_total) * (chart_height - 4))

                    if bar_height > 0:
                        y_offset -= bar_height
                        color = QColor(self.CATEGORY_COLORS.get(category, "#888888"))
                        painter.fillRect(
                            x, y_offset,
                            bar_width, bar_height,
                            color,
                        )

                # Draw month label
                month_label = self._format_month_label(month_data.get("month", ""))
                painter.setPen(QColor(theme.text_secondary))
                painter.setFont(QFont("", 8))
                label_rect = painter.boundingRect(
                    x, chart_height + 2, bar_width, 18,
                    Qt.AlignmentFlag.AlignCenter,
                    month_label,
                )
                painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, month_label)

        else:
            # Grouped bar layout
            group_width = len(categories) * self.BAR_WIDTH + (len(categories) - 1) * self.BAR_SPACING
            total_width = num_months * group_width + (num_months - 1) * self.BAR_GROUP_SPACING
            start_x = (width - total_width) // 2

            for i, month_data in enumerate(self._data):
                group_x = start_x + i * (group_width + self.BAR_GROUP_SPACING)

                for j, category in enumerate(categories):
                    value = float(month_data.get(category, 0))
                    bar_height = max(2, int((value / max_total) * (chart_height - 4))) if value > 0 else 0

                    if bar_height > 0:
                        x = group_x + j * (self.BAR_WIDTH + self.BAR_SPACING)
                        y = chart_height - bar_height
                        color = QColor(self.CATEGORY_COLORS.get(category, "#888888"))
                        painter.fillRect(
                            x, y,
                            self.BAR_WIDTH, bar_height,
                            color,
                        )

                # Draw month label
                month_label = self._format_month_label(month_data.get("month", ""))
                painter.setPen(QColor(theme.text_secondary))
                painter.setFont(QFont("", 8))
                label_x = group_x
                label_width = group_width
                painter.drawText(
                    label_x, chart_height + 2,
                    label_width, 18,
                    Qt.AlignmentFlag.AlignCenter,
                    month_label,
                )

        painter.end()

    def _format_month_label(self, month_str: str) -> str:
        """Format month string for display.

        Args:
            month_str: Month in YYYY-MM format.

        Returns:
            Short month label (e.g., "Aug").
        """
        try:
            year, month = month_str.split("-")
            month_names = [
                "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
            ]
            return month_names[int(month)]
        except (ValueError, IndexError):
            return month_str[:3] if month_str else ""


class MonthlyOverviewSection(GlassCard):
    """Section containing monthly overview chart with title and legend.

    Shows:
    - Section title "Monthly Overview"
    - Grouped bar chart
    - Color legend for categories
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the monthly overview section.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent, padding=16)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the section UI components."""
        layout = QVBoxLayout(self.content_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        theme = ThemeManager.get_theme()

        # Section title
        title_label = QLabel("Monthly Overview")
        title_label.setFont(QFont("", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {theme.text_primary};")
        layout.addWidget(title_label)

        # Chart
        self._chart = MonthlyOverviewChart(height=100)
        layout.addWidget(self._chart)

        # Legend
        legend_layout = QHBoxLayout()
        legend_layout.setSpacing(16)
        legend_layout.addStretch()

        # Create legend items
        for name, color in [
            ("Grocery", MonthlyOverviewChart.CATEGORY_COLORS["grocery"]),
            ("Entertainment", MonthlyOverviewChart.CATEGORY_COLORS["entertainment"]),
            ("Eat Out", MonthlyOverviewChart.CATEGORY_COLORS["eat_out"]),
        ]:
            item_layout = QHBoxLayout()
            item_layout.setSpacing(4)

            # Color indicator
            color_label = QLabel()
            color_label.setFixedSize(12, 12)
            color_label.setStyleSheet(f"""
                background-color: {color};
                border-radius: 2px;
            """)
            item_layout.addWidget(color_label)

            # Category name
            name_label = QLabel(name)
            name_label.setFont(QFont("", 10))
            name_label.setStyleSheet(f"color: {theme.text_secondary};")
            item_layout.addWidget(name_label)

            legend_layout.addLayout(item_layout)

        legend_layout.addStretch()
        layout.addLayout(legend_layout)

    def set_data(self, monthly_totals: list[dict]) -> None:
        """Set the chart data.

        Args:
            monthly_totals: List of monthly totals with category breakdowns.
        """
        self._chart.set_data(monthly_totals)

    @property
    def chart(self) -> MonthlyOverviewChart:
        """Get the chart widget."""
        return self._chart
