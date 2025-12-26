"""Temperature display component for showing room temperature.

Displays current temperature reading with staleness indicator.
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class TemperatureDisplay(QWidget):
    """Temperature display component.

    Shows current room temperature with visual indicator for staleness.

    Signals:
        stale_state_changed: Emitted when staleness state changes.
    """

    stale_state_changed = Signal(bool)  # is_stale

    # Style constants
    BACKGROUND_COLOR = "#1e3a2a"
    BORDER_COLOR = "#3ab54a"
    BORDER_COLOR_STALE = "#b5a03a"
    TEXT_COLOR = "#eaeaea"
    UNIT_COLOR = "#a0c0a0"
    STALE_COLOR = "#c0a050"
    NO_DATA_COLOR = "#6a6a8a"

    # Staleness threshold (3x update interval of 30 seconds)
    STALE_THRESHOLD_SECONDS = 90

    def __init__(
        self,
        compact: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the temperature display.

        Args:
            compact: Whether to use compact display mode.
            parent: Parent widget.
        """
        super().__init__(parent)

        self._compact = compact
        self._temperature_data: Optional[Dict[str, Any]] = None
        self._is_stale = False

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the temperature display UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Container frame
        self._frame = QFrame()
        self._frame.setFrameShape(QFrame.Shape.StyledPanel)
        self._update_frame_style()

        frame_layout = QVBoxLayout(self._frame)
        frame_layout.setContentsMargins(16, 12, 16, 12)
        frame_layout.setSpacing(4)

        # Header with icon placeholder
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        header_label = QLabel("Room Temperature")
        header_label.setStyleSheet(f"color: {self.TEXT_COLOR};")
        header_font = QFont()
        header_font.setPointSize(12)
        header_label.setFont(header_font)
        header_layout.addWidget(header_label)
        header_layout.addStretch()

        # Stale indicator
        self._stale_indicator = QLabel()
        self._stale_indicator.setStyleSheet(f"color: {self.STALE_COLOR};")
        stale_font = QFont()
        stale_font.setPointSize(10)
        self._stale_indicator.setFont(stale_font)
        self._stale_indicator.hide()
        header_layout.addWidget(self._stale_indicator)

        frame_layout.addLayout(header_layout)

        # Temperature value
        value_layout = QHBoxLayout()
        value_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_layout.setSpacing(4)

        self._value_label = QLabel("--")
        self._value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        value_font = QFont()
        value_font.setPointSize(32 if self._compact else 48)
        value_font.setBold(True)
        self._value_label.setFont(value_font)
        self._value_label.setStyleSheet(f"color: {self.TEXT_COLOR};")
        value_layout.addWidget(self._value_label)

        self._unit_label = QLabel("°C")
        self._unit_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        unit_font = QFont()
        unit_font.setPointSize(16 if self._compact else 24)
        self._unit_label.setFont(unit_font)
        self._unit_label.setStyleSheet(f"color: {self.UNIT_COLOR};")
        value_layout.addWidget(self._unit_label)

        frame_layout.addLayout(value_layout)

        layout.addWidget(self._frame)

    def _update_frame_style(self) -> None:
        """Update frame border based on staleness."""
        border_color = self.BORDER_COLOR_STALE if self._is_stale else self.BORDER_COLOR
        self._frame.setStyleSheet(f"""
            QFrame {{
                background-color: {self.BACKGROUND_COLOR};
                border: 2px solid {border_color};
                border-radius: 8px;
            }}
        """)

    def set_temperature(self, temperature_data: Optional[Dict[str, Any]]) -> None:
        """Set the temperature reading to display.

        Args:
            temperature_data: Temperature data dictionary with value_celsius,
                            recorded_at, and sensor_id. None to show no data.
        """
        self._temperature_data = temperature_data
        self._update_display()

    def _update_display(self) -> None:
        """Update the temperature display."""
        if not self._temperature_data:
            self._value_label.setText("--")
            self._value_label.setStyleSheet(f"color: {self.NO_DATA_COLOR};")
            self._stale_indicator.hide()
            self._is_stale = False
            self._update_frame_style()
            return

        # Update temperature value
        value = self._temperature_data.get("value_celsius")
        if value is not None:
            self._value_label.setText(f"{value:.1f}")
            self._value_label.setStyleSheet(f"color: {self.TEXT_COLOR};")
        else:
            self._value_label.setText("--")
            self._value_label.setStyleSheet(f"color: {self.NO_DATA_COLOR};")

        # Check staleness
        recorded_at = self._parse_time(self._temperature_data.get("recorded_at", ""))
        was_stale = self._is_stale

        if recorded_at:
            now = datetime.now(timezone.utc)
            age = now - recorded_at
            self._is_stale = age > timedelta(seconds=self.STALE_THRESHOLD_SECONDS)

            if self._is_stale:
                # Show stale indicator
                minutes = int(age.total_seconds() / 60)
                self._stale_indicator.setText(f"({minutes}m ago)")
                self._stale_indicator.show()
            else:
                self._stale_indicator.hide()
        else:
            self._is_stale = False
            self._stale_indicator.hide()

        # Emit signal if staleness changed
        if was_stale != self._is_stale:
            self._update_frame_style()
            self.stale_state_changed.emit(self._is_stale)

    def _parse_time(self, time_str: str) -> Optional[datetime]:
        """Parse ISO format time string.

        Args:
            time_str: ISO format datetime string.

        Returns:
            Parsed datetime or None.
        """
        if not time_str:
            return None

        try:
            time_str = time_str.replace("Z", "+00:00")
            dt = datetime.fromisoformat(time_str)
            # Ensure timezone awareness (assume UTC if naive)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, TypeError):
            return None

    @property
    def is_stale(self) -> bool:
        """Check if the temperature reading is stale."""
        return self._is_stale

    def set_compact(self, compact: bool) -> None:
        """Set compact display mode.

        Args:
            compact: Whether to use compact mode.
        """
        if self._compact != compact:
            self._compact = compact
            # Recreate UI with new size
            # For now, just update font sizes
            value_font = self._value_label.font()
            value_font.setPointSize(32 if compact else 48)
            self._value_label.setFont(value_font)

            unit_font = self._unit_label.font()
            unit_font.setPointSize(16 if compact else 24)
            self._unit_label.setFont(unit_font)
