"""Current weather display component.

Shows the current temperature, weather condition, and additional details
like humidity and wind speed.
"""

from typing import Any, Dict, Optional

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


# Weather condition to emoji mapping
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


class CurrentWeatherDisplay(QFrame):
    """Widget displaying current weather conditions.

    Shows:
    - Large temperature display
    - Weather condition icon and text
    - Humidity and wind speed (optional)
    """

    BACKGROUND_COLOR = "#2a2a4a"
    TEXT_COLOR = "#eaeaea"
    ACCENT_COLOR = "#4a90d9"
    SECONDARY_COLOR = "#8a8aaa"

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the current weather display.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._compact = False
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the widget UI."""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.BACKGROUND_COLOR};
                border-radius: 12px;
                padding: 16px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Title
        self._title_label = QLabel("Current Weather")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self._title_label.setFont(title_font)
        self._title_label.setStyleSheet(f"color: {self.ACCENT_COLOR};")
        layout.addWidget(self._title_label)

        # Main weather display (temperature + icon)
        main_row = QHBoxLayout()
        main_row.setSpacing(16)

        # Temperature
        self._temp_label = QLabel("--°C")
        temp_font = QFont()
        temp_font.setPointSize(48)
        temp_font.setBold(True)
        self._temp_label.setFont(temp_font)
        self._temp_label.setStyleSheet(f"color: {self.TEXT_COLOR};")
        main_row.addWidget(self._temp_label)

        main_row.addStretch()

        # Weather icon (emoji)
        self._icon_label = QLabel("☀️")
        icon_font = QFont()
        icon_font.setPointSize(48)
        self._icon_label.setFont(icon_font)
        main_row.addWidget(self._icon_label)

        layout.addLayout(main_row)

        # Condition text
        self._condition_label = QLabel("--")
        condition_font = QFont()
        condition_font.setPointSize(16)
        self._condition_label.setFont(condition_font)
        self._condition_label.setStyleSheet(f"color: {self.SECONDARY_COLOR};")
        layout.addWidget(self._condition_label)

        # Details row (humidity + wind)
        details_row = QHBoxLayout()
        details_row.setSpacing(24)

        # Humidity
        humidity_container = QVBoxLayout()
        humidity_container.setSpacing(2)

        humidity_title = QLabel("Humidity")
        humidity_title.setStyleSheet(f"color: {self.SECONDARY_COLOR}; font-size: 10px;")
        humidity_container.addWidget(humidity_title)

        self._humidity_label = QLabel("--%")
        humidity_font = QFont()
        humidity_font.setPointSize(14)
        self._humidity_label.setFont(humidity_font)
        self._humidity_label.setStyleSheet(f"color: {self.TEXT_COLOR};")
        humidity_container.addWidget(self._humidity_label)

        details_row.addLayout(humidity_container)

        # Wind speed
        wind_container = QVBoxLayout()
        wind_container.setSpacing(2)

        wind_title = QLabel("Wind")
        wind_title.setStyleSheet(f"color: {self.SECONDARY_COLOR}; font-size: 10px;")
        wind_container.addWidget(wind_title)

        self._wind_label = QLabel("-- km/h")
        wind_font = QFont()
        wind_font.setPointSize(14)
        self._wind_label.setFont(wind_font)
        self._wind_label.setStyleSheet(f"color: {self.TEXT_COLOR};")
        wind_container.addWidget(self._wind_label)

        details_row.addLayout(wind_container)
        details_row.addStretch()

        layout.addLayout(details_row)
        layout.addStretch()

    def set_weather(self, weather_data: Optional[Dict[str, Any]]) -> None:
        """Set the current weather data.

        Args:
            weather_data: Current weather dictionary with temperature, condition, etc.
        """
        if weather_data is None:
            self._temp_label.setText("--°C")
            self._icon_label.setText("❓")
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

        # Condition icon
        condition = weather_data.get("condition", "unknown")
        emoji = CONDITION_EMOJIS.get(condition, "❓")
        self._icon_label.setText(emoji)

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

            icon_font = QFont()
            icon_font.setPointSize(36)
            self._icon_label.setFont(icon_font)
        else:
            # Normal fonts
            temp_font = QFont()
            temp_font.setPointSize(48)
            temp_font.setBold(True)
            self._temp_label.setFont(temp_font)

            icon_font = QFont()
            icon_font.setPointSize(48)
            self._icon_label.setFont(icon_font)
