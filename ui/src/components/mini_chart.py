"""Mini sparkline chart component for budget trends.

Provides a compact bar chart for displaying spending trends
within budget category cards.
"""

from decimal import Decimal
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

from src.theme import ThemeManager


class MiniSparkline(QWidget):
    """Compact bar chart for displaying spending trends.

    Shows a simple bar chart with 5 bars representing monthly spending.
    Each bar height is proportional to the spending amount.
    Uses theme-aware colors.
    """

    # Default colors
    BAR_COLOR = "#4a90d9"  # Accent blue
    BAR_COLOR_CURRENT = "#4caf50"  # Green for current month

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        height: int = 40,
        bar_spacing: int = 4,
        show_current_highlight: bool = True,
    ) -> None:
        """Initialize the mini sparkline.

        Args:
            parent: Parent widget.
            height: Height of the chart in pixels.
            bar_spacing: Space between bars in pixels.
            show_current_highlight: Whether to highlight the current month bar.
        """
        super().__init__(parent)

        self._data: list[Decimal] = []
        self._height = height
        self._bar_spacing = bar_spacing
        self._show_current_highlight = show_current_highlight

        self.setMinimumHeight(height)
        self.setMaximumHeight(height)

    def set_data(self, data: list[Decimal]) -> None:
        """Set the chart data.

        Args:
            data: List of spending amounts (oldest to newest).
        """
        self._data = data
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the sparkline chart."""
        if not self._data:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        theme = ThemeManager.get_theme()

        # Calculate dimensions
        width = self.width()
        height = self.height()
        num_bars = len(self._data)

        if num_bars == 0:
            painter.end()
            return

        # Calculate bar width and spacing
        total_spacing = self._bar_spacing * (num_bars - 1) if num_bars > 1 else 0
        bar_width = max(4, (width - total_spacing) // num_bars)

        # Find max value for scaling
        max_value = max(self._data) if self._data else Decimal("1")
        if max_value <= 0:
            max_value = Decimal("1")

        # Draw bars
        x = 0
        for i, value in enumerate(self._data):
            # Calculate bar height (minimum 2px for visibility)
            bar_height = max(2, int(float(value / max_value) * (height - 4)))

            # Determine bar color
            is_current = (i == num_bars - 1) and self._show_current_highlight
            if is_current:
                bar_color = QColor(self.BAR_COLOR_CURRENT)
            else:
                bar_color = QColor(self.BAR_COLOR)
                bar_color.setAlpha(180)

            # Draw bar from bottom
            y = height - bar_height
            painter.fillRect(
                x, y,
                bar_width, bar_height,
                bar_color,
            )

            x += bar_width + self._bar_spacing

        painter.end()

    @property
    def has_data(self) -> bool:
        """Check if chart has data to display."""
        return len(self._data) > 0


class MiniSparklineWithLabel(QWidget):
    """Mini sparkline with an optional label below.

    Shows a sparkline chart with a "Last 5 months" label or
    a message when insufficient data is available.
    """

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        chart_height: int = 40,
        min_months: int = 2,
    ) -> None:
        """Initialize the sparkline with label.

        Args:
            parent: Parent widget.
            chart_height: Height of the chart portion.
            min_months: Minimum months of data required to show chart.
        """
        from PySide6.QtWidgets import QVBoxLayout, QLabel
        from PySide6.QtGui import QFont

        super().__init__(parent)

        self._min_months = min_months

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Sparkline chart
        self._chart = MiniSparkline(height=chart_height)
        layout.addWidget(self._chart)

        # Label
        theme = ThemeManager.get_theme()
        self._label = QLabel("Last 5 months")
        self._label.setFont(QFont("", 10))
        self._label.setStyleSheet(f"color: {theme.text_secondary};")
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._label)

        # Message for insufficient data
        self._message_label = QLabel()
        self._message_label.setFont(QFont("", 10))
        self._message_label.setStyleSheet(f"color: {theme.text_secondary};")
        self._message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._message_label.hide()
        layout.addWidget(self._message_label)

    def set_data(self, data: list[Decimal]) -> None:
        """Set the chart data.

        Args:
            data: List of spending amounts (oldest to newest).
        """
        if len(data) >= self._min_months:
            # Sufficient data - show chart
            self._chart.set_data(data)
            self._chart.show()
            self._label.show()
            self._message_label.hide()
        elif len(data) > 0:
            # Some data but insufficient - show what we have with message
            self._chart.set_data(data)
            self._chart.show()
            self._label.setText(f"Last {len(data)} month(s)")
            self._label.show()
            self._message_label.hide()
        else:
            # No data - show message
            self._chart.hide()
            self._label.hide()
            self._message_label.setText("No historical data")
            self._message_label.show()

    @property
    def chart(self) -> MiniSparkline:
        """Get the sparkline chart widget."""
        return self._chart
