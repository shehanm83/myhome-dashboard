"""Weather icon component using SVG graphics.

Provides beautiful weather icons as a replacement for emoji.
"""

from pathlib import Path
from typing import Dict, Optional

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


# Mapping from weather conditions to icon filenames (daytime)
CONDITION_ICONS: Dict[str, str] = {
    # Clear conditions
    "clear": "clear.svg",
    "mainly_clear": "mainly_clear.svg",
    "partly_cloudy": "partly_cloudy.svg",
    # Cloudy conditions
    "overcast": "overcast.svg",
    # Fog conditions
    "fog": "fog.svg",
    "depositing_rime_fog": "fog.svg",
    # Drizzle conditions
    "drizzle_light": "drizzle.svg",
    "drizzle_moderate": "rain.svg",
    "drizzle_dense": "rain.svg",
    # Freezing drizzle
    "freezing_drizzle_light": "freezing_rain.svg",
    "freezing_drizzle_dense": "freezing_rain.svg",
    # Rain conditions
    "rain_slight": "rain.svg",
    "rain_moderate": "rain.svg",
    "rain_heavy": "rain_heavy.svg",
    # Freezing rain
    "freezing_rain_light": "freezing_rain.svg",
    "freezing_rain_heavy": "freezing_rain.svg",
    # Snow conditions
    "snow_slight": "snow.svg",
    "snow_moderate": "snow.svg",
    "snow_heavy": "snow_heavy.svg",
    "snow_grains": "snow.svg",
    # Shower conditions
    "rain_showers_slight": "drizzle.svg",
    "rain_showers_moderate": "rain.svg",
    "rain_showers_violent": "thunderstorm.svg",
    "snow_showers_slight": "snow.svg",
    "snow_showers_heavy": "snow_heavy.svg",
    # Thunderstorm conditions
    "thunderstorm": "thunderstorm.svg",
    "thunderstorm_hail_slight": "thunderstorm.svg",
    "thunderstorm_hail_heavy": "thunderstorm.svg",
    # Unknown
    "unknown": "unknown.svg",
}

# Night variants for conditions that look different at night
NIGHT_CONDITION_ICONS: Dict[str, str] = {
    "clear": "clear_night.svg",
    "mainly_clear": "mainly_clear_night.svg",
    "partly_cloudy": "partly_cloudy_night.svg",
}

# Fallback emoji for missing icons (daytime)
FALLBACK_EMOJIS: Dict[str, str] = {
    "clear": "☀️",
    "mainly_clear": "🌤️",
    "partly_cloudy": "⛅",
    "overcast": "☁️",
    "fog": "🌫️",
    "drizzle": "🌦️",
    "rain": "🌧️",
    "rain_heavy": "🌧️",
    "freezing_rain": "🌨️",
    "snow": "❄️",
    "snow_heavy": "❄️",
    "thunderstorm": "⛈️",
    "unknown": "❓",
}

# Night fallback emojis
NIGHT_FALLBACK_EMOJIS: Dict[str, str] = {
    "clear": "🌙",
    "mainly_clear": "🌙",
    "partly_cloudy": "🌙",
}

# Get assets directory path (ui/assets/weather/)
ASSETS_DIR = Path(__file__).parent.parent.parent / "assets" / "weather"


class WeatherIcon(QWidget):
    """SVG-based weather icon widget.

    Displays colorful weather icons that scale nicely.
    Falls back to emoji if SVG is not available.

    Usage:
        icon = WeatherIcon(condition="clear", size=64)
        icon.set_condition("rain")
    """

    def __init__(
        self,
        condition: str = "unknown",
        size: int = 64,
        is_day: bool = True,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the weather icon.

        Args:
            condition: Weather condition code.
            size: Icon size in pixels.
            is_day: True for daytime, False for nighttime icons.
            parent: Parent widget.
        """
        super().__init__(parent)
        self._condition = condition
        self._size = size
        self._is_day = is_day

        self._setup_ui()
        self.set_condition(condition, is_day)

    def _setup_ui(self) -> None:
        """Set up the widget layout."""
        self.setFixedSize(QSize(self._size, self._size))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # SVG widget for icon display
        self._svg_widget = QSvgWidget()
        self._svg_widget.setFixedSize(QSize(self._size, self._size))
        layout.addWidget(self._svg_widget)

        # Fallback label for emoji (hidden by default)
        self._fallback_label = QLabel()
        self._fallback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._fallback_label.setStyleSheet(f"font-size: {self._size - 16}px;")
        self._fallback_label.hide()
        layout.addWidget(self._fallback_label)

    def set_condition(self, condition: str, is_day: bool = True) -> None:
        """Set the weather condition to display.

        Args:
            condition: Weather condition code (e.g., "clear", "rain").
            is_day: True for daytime, False for nighttime icons.
        """
        self._condition = condition.lower()
        self._is_day = is_day

        # Get icon filename for this condition
        # Use night variant if available and it's nighttime
        if not is_day and self._condition in NIGHT_CONDITION_ICONS:
            icon_name = NIGHT_CONDITION_ICONS[self._condition]
        else:
            icon_name = CONDITION_ICONS.get(self._condition, "unknown.svg")

        icon_path = ASSETS_DIR / icon_name

        if icon_path.exists():
            # Use SVG icon
            self._svg_widget.load(str(icon_path))
            self._svg_widget.show()
            self._fallback_label.hide()
        else:
            # Fallback to emoji
            emoji = self._get_fallback_emoji()
            self._fallback_label.setText(emoji)
            self._fallback_label.show()
            self._svg_widget.hide()

    def _get_fallback_emoji(self) -> str:
        """Get fallback emoji for current condition.

        Returns:
            Emoji string for the weather condition.
        """
        # Use night emoji if nighttime and available
        if not self._is_day and self._condition in NIGHT_FALLBACK_EMOJIS:
            return NIGHT_FALLBACK_EMOJIS[self._condition]

        # Try direct match first
        if self._condition in FALLBACK_EMOJIS:
            return FALLBACK_EMOJIS[self._condition]

        # Try to find a base condition match
        for key in FALLBACK_EMOJIS:
            if key in self._condition:
                return FALLBACK_EMOJIS[key]

        return FALLBACK_EMOJIS["unknown"]

    def set_size(self, size: int) -> None:
        """Update the icon size.

        Args:
            size: New size in pixels.
        """
        self._size = size
        self.setFixedSize(QSize(size, size))
        self._svg_widget.setFixedSize(QSize(size, size))
        self._fallback_label.setStyleSheet(f"font-size: {size - 16}px;")

    @property
    def condition(self) -> str:
        """Get current weather condition."""
        return self._condition

    @property
    def size(self) -> int:
        """Get current icon size."""
        return self._size


class AnimatedWeatherIcon(WeatherIcon):
    """Weather icon with optional animation effects.

    Future enhancement: Add subtle animations for rain, snow, etc.
    """

    def __init__(
        self,
        condition: str = "unknown",
        size: int = 64,
        animated: bool = True,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize animated weather icon.

        Args:
            condition: Weather condition code.
            size: Icon size in pixels.
            animated: Whether to enable animations.
            parent: Parent widget.
        """
        super().__init__(condition, size, parent)
        self._animated = animated

    def set_animated(self, animated: bool) -> None:
        """Enable or disable animations.

        Args:
            animated: Whether animations should be enabled.
        """
        self._animated = animated
