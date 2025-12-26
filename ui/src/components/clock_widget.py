"""Modern clock widget component.

Provides a clean, modern clock widget with light theme aesthetic.
Inspired by modern smart home dashboard designs.
"""

from datetime import datetime
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QLabel, QVBoxLayout, QWidget


class GlassCard(QWidget):
    """A frosted glass style card container."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._setup_shadow()

    def _setup_shadow(self) -> None:
        """Add subtle drop shadow."""
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)

    def paintEvent(self, event) -> None:
        """Paint the frosted glass background."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 24, 24)

        # Fill with semi-transparent white (glass effect)
        painter.fillPath(path, QColor(255, 255, 255, 220))

        # Subtle border
        painter.setPen(QColor(255, 255, 255, 180))
        painter.drawPath(path)

        painter.end()


class ClockWidget(QWidget):
    """Modern clock display widget with clean, minimal design.

    Features a large digital time display with date,
    using a light theme with glassmorphism effects.
    """

    # Modern color palette
    BACKGROUND_START = "#e8eaed"
    BACKGROUND_END = "#f8f9fa"
    TEXT_PRIMARY = "#202124"
    TEXT_SECONDARY = "#5f6368"
    ACCENT_COLOR = "#1a73e8"

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the clock widget."""
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the widget UI structure."""
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Glass card container
        self._card = GlassCard()
        card_layout = QVBoxLayout(self._card)
        card_layout.setContentsMargins(48, 40, 48, 40)
        card_layout.setSpacing(8)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Greeting/Date label (smaller, above time)
        self._date_label = QLabel()
        self._date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        date_font = QFont("SF Pro Display", 20)
        date_font.setWeight(QFont.Weight.Normal)
        self._date_label.setFont(date_font)
        self._date_label.setStyleSheet(f"color: {self.TEXT_SECONDARY}; background: transparent;")
        card_layout.addWidget(self._date_label)

        # Large time display
        self._time_label = QLabel()
        self._time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_font = QFont("SF Pro Display", 96)
        time_font.setWeight(QFont.Weight.Bold)
        self._time_label.setFont(time_font)
        self._time_label.setStyleSheet(f"color: {self.TEXT_PRIMARY}; background: transparent;")
        card_layout.addWidget(self._time_label)

        # Day of week label (accent color)
        self._day_label = QLabel()
        self._day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        day_font = QFont("SF Pro Display", 18)
        day_font.setWeight(QFont.Weight.Medium)
        self._day_label.setFont(day_font)
        self._day_label.setStyleSheet(f"color: {self.ACCENT_COLOR}; background: transparent;")
        card_layout.addWidget(self._day_label)

        self._card.setMinimumSize(450, 280)
        layout.addWidget(self._card, alignment=Qt.AlignmentFlag.AlignCenter)

    def paintEvent(self, event) -> None:
        """Paint the gradient background."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Soft gradient background
        from PySide6.QtGui import QLinearGradient
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(self.BACKGROUND_START))
        gradient.setColorAt(1, QColor(self.BACKGROUND_END))
        painter.fillRect(self.rect(), gradient)

        painter.end()

    def update_time(self, current_time: Optional[datetime] = None) -> None:
        """Update the displayed time and date."""
        if current_time is None:
            current_time = datetime.now()

        # Time: HH:MM format
        time_str = current_time.strftime("%H:%M")
        self._time_label.setText(time_str)

        # Date: "December 26, 2025"
        date_str = current_time.strftime("%B %d, %Y")
        self._date_label.setText(date_str)

        # Day: "Friday"
        day_str = current_time.strftime("%A")
        self._day_label.setText(day_str)

    def set_greeting(self, name: str = "") -> None:
        """Set a personalized greeting."""
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"

        if name:
            self._date_label.setText(f"{greeting}, {name}")

    @property
    def time_label(self) -> QLabel:
        """Get the time label widget."""
        return self._time_label

    @property
    def date_label(self) -> QLabel:
        """Get the date label widget."""
        return self._date_label

    @property
    def day_label(self) -> QLabel:
        """Get the day label widget."""
        return self._day_label
