"""Current weather display component with glassmorphism styling.

Shows the current temperature, weather condition, and additional details
like humidity and wind speed using theme-aware styling.
"""

from typing import Any, Dict, Optional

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


class CurrentWeatherDisplay(QWidget):
    """Widget displaying current weather conditions with glassmorphism styling.

    Shows:
    - Large temperature display
    - Weather condition icon (SVG-based)
    - Humidity and wind speed details
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the current weather display.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._compact = False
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
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Title
        self._title_label = QLabel("Current Weather")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setStyleSheet(
            f"color: {theme.accent_primary}; background: transparent;"
        )
        layout.addWidget(self._title_label)

        # Main weather display (temperature + icon)
        main_row = QHBoxLayout()
        main_row.setSpacing(24)

        # Temperature
        self._temp_label = QLabel("--°C")
        temp_font = QFont()
        temp_font.setPointSize(52)
        temp_font.setBold(True)
        self._temp_label.setFont(temp_font)
        self._temp_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        main_row.addWidget(self._temp_label)

        main_row.addStretch()

        # Weather icon (SVG) - Very large size to dominate the card
        self._weather_icon = WeatherIcon(condition="unknown", size=220)
        main_row.addWidget(self._weather_icon)

        layout.addLayout(main_row)

        # Condition text
        self._condition_label = QLabel("--")
        condition_font = QFont()
        condition_font.setPointSize(16)
        self._condition_label.setFont(condition_font)
        self._condition_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        layout.addWidget(self._condition_label)

        # Details row (humidity + wind)
        details_row = QHBoxLayout()
        details_row.setSpacing(32)

        # Humidity
        humidity_container = QVBoxLayout()
        humidity_container.setSpacing(4)

        humidity_title = QLabel("Humidity")
        humidity_title.setStyleSheet(
            f"color: {theme.text_muted}; font-size: 11px; background: transparent;"
        )
        humidity_container.addWidget(humidity_title)

        self._humidity_label = QLabel("--%")
        humidity_font = QFont()
        humidity_font.setPointSize(16)
        humidity_font.setBold(True)
        self._humidity_label.setFont(humidity_font)
        self._humidity_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        humidity_container.addWidget(self._humidity_label)

        details_row.addLayout(humidity_container)

        # Wind speed
        wind_container = QVBoxLayout()
        wind_container.setSpacing(4)

        wind_title = QLabel("Wind")
        wind_title.setStyleSheet(
            f"color: {theme.text_muted}; font-size: 11px; background: transparent;"
        )
        wind_container.addWidget(wind_title)

        self._wind_label = QLabel("-- km/h")
        wind_font = QFont()
        wind_font.setPointSize(16)
        wind_font.setBold(True)
        self._wind_label.setFont(wind_font)
        self._wind_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        wind_container.addWidget(self._wind_label)

        details_row.addLayout(wind_container)
        details_row.addStretch()

        layout.addLayout(details_row)
        layout.addStretch()

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._title_label.setStyleSheet(
            f"color: {theme.accent_primary}; background: transparent;"
        )
        self._temp_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._condition_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        self._humidity_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._wind_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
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

    def set_weather(self, weather_data: Optional[Dict[str, Any]]) -> None:
        """Set the current weather data.

        Args:
            weather_data: Current weather dictionary with temperature, condition, etc.
        """
        if weather_data is None:
            self._temp_label.setText("--°C")
            self._weather_icon.set_condition("unknown")
            self._condition_label.setText("No data available")
            self._humidity_label.setText("--%")
            self._wind_label.setText("-- km/h")
            return

        # Temperature
        temp = weather_data.get("temperature")
        if temp is not None:
            self._temp_label.setText(f"{temp:.1f}°C")
        else:
            self._temp_label.setText("--°C")

        # Condition icon (use night icon if not daytime)
        condition = weather_data.get("condition", "unknown")
        is_day = weather_data.get("is_day", True)
        self._weather_icon.set_condition(condition, is_day)

        # Condition text
        condition_text = weather_data.get("condition_text", "Unknown")
        self._condition_label.setText(condition_text)

        # Humidity
        humidity = weather_data.get("humidity")
        if humidity is not None:
            self._humidity_label.setText(f"{humidity}%")
        else:
            self._humidity_label.setText("--%")

        # Wind speed
        wind = weather_data.get("wind_speed")
        if wind is not None:
            self._wind_label.setText(f"{wind:.1f} km/h")
        else:
            self._wind_label.setText("-- km/h")

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        self._compact = compact

        if compact:
            # Smaller fonts in compact mode
            temp_font = QFont()
            temp_font.setPointSize(36)
            temp_font.setBold(True)
            self._temp_label.setFont(temp_font)

            self._weather_icon.set_size(160)
        else:
            # Normal fonts
            temp_font = QFont()
            temp_font.setPointSize(52)
            temp_font.setBold(True)
            self._temp_label.setFont(temp_font)

            self._weather_icon.set_size(220)
