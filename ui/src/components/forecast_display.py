"""5-day weather forecast display component with glassmorphism styling.

Shows a horizontal list of daily weather forecasts with
temperature range and weather icons using theme-aware styling.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from src.components.weather_icon import WeatherIcon
from src.theme import ThemeManager


class ForecastDayCard(QWidget):
    """Widget displaying a single day's forecast with glassmorphism styling."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the forecast day card.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._setup_ui()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the widget UI."""
        self.setMinimumWidth(90)

        theme = ThemeManager.get_theme()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Day name
        self._day_label = QLabel("--")
        day_font = QFont()
        day_font.setPointSize(12)
        day_font.setBold(True)
        self._day_label.setFont(day_font)
        self._day_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._day_label)

        # Weather icon (SVG)
        self._weather_icon = WeatherIcon(condition="unknown", size=40)
        layout.addWidget(self._weather_icon, alignment=Qt.AlignmentFlag.AlignCenter)

        # Temperature range
        self._temp_label = QLabel("--° / --°")
        temp_font = QFont()
        temp_font.setPointSize(11)
        self._temp_label.setFont(temp_font)
        self._temp_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        self._temp_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._temp_label)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._day_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._temp_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the glassmorphism background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 12, 12)

        # Fill with slightly more transparent glass
        bg_color = QColor(theme.glass.background_color)
        bg_color.setAlpha(max(40, theme.glass.background_opacity - 80))
        painter.fillPath(path, bg_color)

        # Subtle border
        border_color = ThemeManager.get_qcolor(theme.glass.border_color)
        painter.setPen(border_color)
        painter.drawPath(path)

        painter.end()

    def set_forecast(self, forecast: Dict[str, Any]) -> None:
        """Set the forecast data.

        Args:
            forecast: Forecast dictionary with date, temp_max, temp_min, condition.
        """
        # Parse date to get day name
        date_str = forecast.get("date", "")
        if date_str:
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d")
                day_name = date.strftime("%a")  # Short day name (Mon, Tue, etc.)
                self._day_label.setText(day_name)
            except ValueError:
                self._day_label.setText("--")
        else:
            self._day_label.setText("--")

        # Weather icon
        condition = forecast.get("condition", "unknown")
        self._weather_icon.set_condition(condition)

        # Temperature range
        temp_max = forecast.get("temp_max")
        temp_min = forecast.get("temp_min")

        if temp_max is not None and temp_min is not None:
            self._temp_label.setText(f"{temp_max:.0f}° / {temp_min:.0f}°")
        else:
            self._temp_label.setText("--° / --°")


class ForecastDisplay(QWidget):
    """Widget displaying 5-day weather forecast with glassmorphism styling.

    Shows a horizontal row of forecast cards, one for each day.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the forecast display.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._compact = False
        self._day_cards: List[ForecastDayCard] = []
        self._setup_ui()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the widget UI."""
        # Add subtle drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 30))
        self.setGraphicsEffect(shadow)

        theme = ThemeManager.get_theme()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        # Title
        self._title_label = QLabel("5-Day Forecast")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setStyleSheet(
            f"color: {theme.accent_primary}; background: transparent;"
        )
        layout.addWidget(self._title_label)

        # Forecast cards row
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(8)

        # Create 5 day cards
        for i in range(5):
            card = ForecastDayCard()
            self._day_cards.append(card)
            cards_layout.addWidget(card)

        layout.addLayout(cards_layout)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._title_label.setStyleSheet(
            f"color: {theme.accent_primary}; background: transparent;"
        )
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the glassmorphism background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(
            0, 0, self.width(), self.height(),
            theme.glass.corner_radius, theme.glass.corner_radius
        )

        # Fill with semi-transparent glass color
        bg_color = QColor(theme.glass.background_color)
        bg_color.setAlpha(theme.glass.background_opacity)
        painter.fillPath(path, bg_color)

        # Subtle border
        border_color = ThemeManager.get_qcolor(theme.glass.border_color)
        painter.setPen(border_color)
        painter.drawPath(path)

        painter.end()

    def set_forecast(self, forecast_list: List[Dict[str, Any]]) -> None:
        """Set the forecast data.

        Args:
            forecast_list: List of 5 forecast dictionaries.
        """
        for i, card in enumerate(self._day_cards):
            if i < len(forecast_list):
                card.set_forecast(forecast_list[i])
            else:
                # Clear card if no data
                card.set_forecast({})

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        self._compact = compact

        if compact:
            # Smaller title in compact mode
            title_font = QFont()
            title_font.setPointSize(12)
            title_font.setBold(True)
            self._title_label.setFont(title_font)
        else:
            title_font = QFont()
            title_font.setPointSize(14)
            title_font.setBold(True)
            self._title_label.setFont(title_font)
