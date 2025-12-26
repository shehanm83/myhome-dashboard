"""5-day weather forecast display component.

Shows a horizontal list of daily weather forecasts with
temperature range and condition icons.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


# Weather condition to emoji mapping (same as current_weather.py)
CONDITION_EMOJIS = {
    "clear": "☀️",
    "mainly_clear": "🌤️",
    "partly_cloudy": "⛅",
    "overcast": "☁️",
    "fog": "🌫️",
    "depositing_rime_fog": "🌫️",
    "drizzle_light": "🌦️",
    "drizzle_moderate": "🌧️",
    "drizzle_dense": "🌧️",
    "freezing_drizzle_light": "🌨️",
    "freezing_drizzle_dense": "🌨️",
    "rain_slight": "🌧️",
    "rain_moderate": "🌧️",
    "rain_heavy": "🌧️",
    "freezing_rain_light": "🌨️",
    "freezing_rain_heavy": "🌨️",
    "snow_slight": "🌨️",
    "snow_moderate": "❄️",
    "snow_heavy": "❄️",
    "snow_grains": "❄️",
    "rain_showers_slight": "🌦️",
    "rain_showers_moderate": "🌧️",
    "rain_showers_violent": "⛈️",
    "snow_showers_slight": "🌨️",
    "snow_showers_heavy": "❄️",
    "thunderstorm": "⛈️",
    "thunderstorm_hail_slight": "⛈️",
    "thunderstorm_hail_heavy": "⛈️",
    "unknown": "❓",
}


class ForecastDayCard(QFrame):
    """Widget displaying a single day's forecast."""

    BACKGROUND_COLOR = "#2a2a4a"
    TEXT_COLOR = "#eaeaea"
    ACCENT_COLOR = "#4a90d9"
    SECONDARY_COLOR = "#8a8aaa"

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the forecast day card.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the widget UI."""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.BACKGROUND_COLOR};
                border-radius: 8px;
                padding: 8px;
            }}
        """)
        self.setMinimumWidth(80)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Day name
        self._day_label = QLabel("--")
        day_font = QFont()
        day_font.setPointSize(11)
        day_font.setBold(True)
        self._day_label.setFont(day_font)
        self._day_label.setStyleSheet(f"color: {self.TEXT_COLOR};")
        self._day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._day_label)

        # Weather icon
        self._icon_label = QLabel("☀️")
        icon_font = QFont()
        icon_font.setPointSize(24)
        self._icon_label.setFont(icon_font)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._icon_label)

        # Temperature range
        self._temp_label = QLabel("--° / --°")
        temp_font = QFont()
        temp_font.setPointSize(10)
        self._temp_label.setFont(temp_font)
        self._temp_label.setStyleSheet(f"color: {self.SECONDARY_COLOR};")
        self._temp_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._temp_label)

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
        emoji = CONDITION_EMOJIS.get(condition, "❓")
        self._icon_label.setText(emoji)

        # Temperature range
        temp_max = forecast.get("temp_max")
        temp_min = forecast.get("temp_min")

        if temp_max is not None and temp_min is not None:
            self._temp_label.setText(f"{temp_max:.0f}° / {temp_min:.0f}°")
        else:
            self._temp_label.setText("--° / --°")


class ForecastDisplay(QFrame):
    """Widget displaying 5-day weather forecast.

    Shows a horizontal row of forecast cards, one for each day.
    """

    BACKGROUND_COLOR = "#1e1e3a"
    TEXT_COLOR = "#eaeaea"
    ACCENT_COLOR = "#4a90d9"

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the forecast display.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._compact = False
        self._day_cards: List[ForecastDayCard] = []
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the widget UI."""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.BACKGROUND_COLOR};
                border-radius: 12px;
                padding: 12px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # Title
        self._title_label = QLabel("5-Day Forecast")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setStyleSheet(f"color: {self.ACCENT_COLOR};")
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
