"""Themed progress bar component for budget display.

Provides a visual progress bar with color thresholds indicating
budget utilization status.
"""

from decimal import Decimal
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath
from PySide6.QtWidgets import QWidget

from src.theme import ThemeManager


class ThemedProgressBar(QWidget):
    """Progress bar with color thresholds for budget status.

    Color thresholds:
    - Green (0-75%): Under budget
    - Yellow (75-90%): Approaching limit
    - Red (90-100%): Near or at limit
    - Purple (>100%): Over budget

    The bar visually shows the percentage filled with the appropriate color.
    When overspent (>100%), shows a full purple bar with overflow indicator.
    """

    # Color thresholds (as percentages)
    THRESHOLD_GREEN = 75
    THRESHOLD_YELLOW = 90
    THRESHOLD_RED = 100

    # Colors
    COLOR_GREEN = "#4caf50"  # Under budget
    COLOR_YELLOW = "#ff9800"  # Approaching limit
    COLOR_RED = "#f44336"  # Near/at limit
    COLOR_PURPLE = "#9c27b0"  # Over budget
    COLOR_BACKGROUND = "#2d2d44"  # Empty portion

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        height: int = 12,
        corner_radius: int = 6,
    ) -> None:
        """Initialize the progress bar.

        Args:
            parent: Parent widget.
            height: Height of the progress bar in pixels.
            corner_radius: Corner radius for rounded corners.
        """
        super().__init__(parent)

        self._value = Decimal("0")
        self._max_value = Decimal("100")
        self._height = height
        self._corner_radius = corner_radius

        self.setMinimumHeight(height)
        self.setMaximumHeight(height)

    @property
    def value(self) -> Decimal:
        """Get current value."""
        return self._value

    @value.setter
    def value(self, val: Decimal) -> None:
        """Set current value."""
        self._value = val
        self.update()

    @property
    def max_value(self) -> Decimal:
        """Get maximum value."""
        return self._max_value

    @max_value.setter
    def max_value(self, val: Decimal) -> None:
        """Set maximum value."""
        self._max_value = val if val > 0 else Decimal("1")
        self.update()

    def set_values(self, spent: Decimal, allocation: Decimal) -> None:
        """Set both spent and allocation values.

        Args:
            spent: Amount spent.
            allocation: Total allocation (max value).
        """
        self._value = spent
        self._max_value = allocation if allocation > 0 else Decimal("1")
        self.update()

    def get_percentage(self) -> float:
        """Calculate current percentage.

        Returns:
            Percentage as float (can be > 100 if overspent).
        """
        if self._max_value <= 0:
            return 0.0
        return float(self._value / self._max_value * 100)

    def get_color_for_percentage(self, percentage: float) -> QColor:
        """Get the appropriate color for a percentage value.

        Args:
            percentage: Current percentage.

        Returns:
            QColor for the percentage level.
        """
        if percentage > self.THRESHOLD_RED:
            return QColor(self.COLOR_PURPLE)
        elif percentage > self.THRESHOLD_YELLOW:
            return QColor(self.COLOR_RED)
        elif percentage > self.THRESHOLD_GREEN:
            return QColor(self.COLOR_YELLOW)
        else:
            return QColor(self.COLOR_GREEN)

    def paintEvent(self, event) -> None:
        """Paint the progress bar."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()

        # Draw background track
        bg_path = QPainterPath()
        bg_path.addRoundedRect(
            0, 0, width, height,
            self._corner_radius, self._corner_radius,
        )
        painter.fillPath(bg_path, QColor(self.COLOR_BACKGROUND))

        # Calculate fill percentage
        percentage = self.get_percentage()

        if percentage > 0:
            # Cap fill width at 100% for visual
            fill_percentage = min(percentage, 100)
            fill_width = int(width * fill_percentage / 100)

            if fill_width > 0:
                # Create clipped path for fill
                fill_path = QPainterPath()
                fill_path.addRoundedRect(
                    0, 0, fill_width, height,
                    self._corner_radius, self._corner_radius,
                )

                # Intersect with background for proper rounded corners
                fill_path = fill_path.intersected(bg_path)

                # Get color based on percentage
                fill_color = self.get_color_for_percentage(percentage)
                painter.fillPath(fill_path, fill_color)

        painter.end()

    @property
    def is_overspent(self) -> bool:
        """Check if budget is overspent (>100%)."""
        return self.get_percentage() > 100

    def get_overspent_amount(self) -> Decimal:
        """Get the amount overspent.

        Returns:
            Overspent amount, or Decimal("0") if under budget.
        """
        if self._value > self._max_value:
            return self._value - self._max_value
        return Decimal("0")
