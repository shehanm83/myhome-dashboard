"""Modern clock widget component.

Provides a clean, modern clock widget with theme support.
Inspired by modern smart home dashboard designs.
"""

from datetime import datetime
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from src.components.glass_card import GlassCard
from src.theme import ThemeManager


class ClockWidget(QWidget):
    """Modern clock display widget with clean, minimal design.

    Features a large digital time display with date,
    using theme-aware colors with glassmorphism effects.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the clock widget."""
        super().__init__(parent)
        self._setup_ui()
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Set up the widget UI structure."""
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Glass card container
        self._card = GlassCard(corner_radius=24, padding=48)
        card_layout = QVBoxLayout(self._card.content_widget)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(8)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        theme = ThemeManager.get_theme()

        # Greeting/Date label (smaller, above time)
        self._date_label = QLabel()
        self._date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        date_font = QFont("SF Pro Display", 20)
        date_font.setWeight(QFont.Weight.Normal)
        self._date_label.setFont(date_font)
        self._date_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        card_layout.addWidget(self._date_label)

        # Large time display
        self._time_label = QLabel()
        self._time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_font = QFont("SF Pro Display", 96)
        time_font.setWeight(QFont.Weight.Bold)
        self._time_label.setFont(time_font)
        self._time_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        card_layout.addWidget(self._time_label)

        # Day of week label (accent color)
        self._day_label = QLabel()
        self._day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        day_font = QFont("SF Pro Display", 18)
        day_font.setWeight(QFont.Weight.Medium)
        self._day_label.setFont(day_font)
        self._day_label.setStyleSheet(
            f"color: {theme.accent_primary}; background: transparent;"
        )
        card_layout.addWidget(self._day_label)

        self._card.setMinimumSize(450, 280)
        layout.addWidget(self._card, alignment=Qt.AlignmentFlag.AlignCenter)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._date_label.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
        self._time_label.setStyleSheet(
            f"color: {theme.text_primary}; background: transparent;"
        )
        self._day_label.setStyleSheet(
            f"color: {theme.accent_primary}; background: transparent;"
        )
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the gradient background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Soft gradient background
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(theme.background_primary))
        gradient.setColorAt(1, QColor(theme.background_secondary))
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
