"""Glassmorphism card component.

Provides a frosted glass style card container with theme-aware styling.
"""

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QVBoxLayout,
    QWidget,
)

from src.theme import ThemeManager


class GlassCard(QWidget):
    """A frosted glass style card container.

    Automatically adapts to current theme (light/dark).
    Content added to this widget will appear inside the glass card.

    Usage:
        card = GlassCard()
        card_layout = QVBoxLayout(card.content_widget)
        card_layout.addWidget(some_content)
    """

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        corner_radius: Optional[int] = None,
        padding: int = 16,
        show_shadow: bool = True,
    ) -> None:
        """Initialize the glass card.

        Args:
            parent: Parent widget.
            corner_radius: Custom corner radius (uses theme default if None).
            padding: Internal padding for content.
            show_shadow: Whether to show drop shadow effect.
        """
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        theme = ThemeManager.get_theme()
        self._corner_radius = corner_radius or theme.glass.corner_radius
        self._padding = padding
        self._show_shadow = show_shadow

        # Content widget for adding child widgets
        self.content_widget = QWidget(self)
        self.content_widget.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(padding, padding, padding, padding)
        layout.addWidget(self.content_widget)

        if show_shadow:
            self._setup_shadow()

        # Register for theme changes
        ThemeManager.on_theme_changed(self._on_theme_changed)

    def _setup_shadow(self) -> None:
        """Add drop shadow effect."""
        theme = ThemeManager.get_theme()
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(theme.glass.shadow_blur)
        shadow.setXOffset(0)
        shadow.setYOffset(theme.glass.shadow_offset_y)
        shadow.setColor(ThemeManager.get_qcolor(theme.glass.shadow_color))
        self.setGraphicsEffect(shadow)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._corner_radius = theme.glass.corner_radius
        if self._show_shadow:
            self._setup_shadow()
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the frosted glass background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(
            0.5,
            0.5,
            self.width() - 1,
            self.height() - 1,
            self._corner_radius,
            self._corner_radius,
        )

        # Fill with semi-transparent background
        bg_color = QColor(theme.glass.background_color)
        bg_color.setAlpha(theme.glass.background_opacity)
        painter.fillPath(path, bg_color)

        # Subtle border
        border_color = ThemeManager.get_qcolor(theme.glass.border_color)
        pen = QPen(border_color, theme.glass.border_width)
        painter.setPen(pen)
        painter.drawPath(path)

        painter.end()


class GlassPanel(QWidget):
    """A larger glass panel for sections/containers.

    Similar to GlassCard but with less prominent styling,
    suitable for larger content areas.
    """

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        corner_radius: int = 16,
        opacity: float = 0.5,
    ) -> None:
        """Initialize the glass panel.

        Args:
            parent: Parent widget.
            corner_radius: Corner radius for rounded corners.
            opacity: Background opacity (0.0 to 1.0).
        """
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._corner_radius = corner_radius
        self._opacity = opacity

        # Content widget
        self.content_widget = QWidget(self)
        self.content_widget.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.content_widget)

    def paintEvent(self, event) -> None:
        """Paint the panel background."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(
            0,
            0,
            self.width(),
            self.height(),
            self._corner_radius,
            self._corner_radius,
        )

        # Fill with semi-transparent background
        bg_color = QColor(theme.glass.background_color)
        bg_color.setAlpha(int(self._opacity * theme.glass.background_opacity))
        painter.fillPath(path, bg_color)

        painter.end()


class GlassButton(QWidget):
    """A glass-styled button with hover effects."""

    def __init__(
        self,
        text: str = "",
        parent: Optional[QWidget] = None,
        corner_radius: int = 12,
    ) -> None:
        """Initialize the glass button.

        Args:
            text: Button text.
            parent: Parent widget.
            corner_radius: Corner radius for rounded corners.
        """
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._text = text
        self._corner_radius = corner_radius
        self._hovered = False
        self._pressed = False

        self.setMinimumHeight(48)

    def setText(self, text: str) -> None:
        """Set button text."""
        self._text = text
        self.update()

    def enterEvent(self, event) -> None:
        """Handle mouse enter."""
        self._hovered = True
        self.update()

    def leaveEvent(self, event) -> None:
        """Handle mouse leave."""
        self._hovered = False
        self.update()

    def mousePressEvent(self, event) -> None:
        """Handle mouse press."""
        self._pressed = True
        self.update()

    def mouseReleaseEvent(self, event) -> None:
        """Handle mouse release."""
        self._pressed = False
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the button."""
        theme = ThemeManager.get_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(
            0,
            0,
            self.width(),
            self.height(),
            self._corner_radius,
            self._corner_radius,
        )

        # Determine opacity based on state
        if self._pressed:
            opacity = 0.3
        elif self._hovered:
            opacity = 0.2
        else:
            opacity = 0.1

        # Fill with semi-transparent background
        if ThemeManager.is_dark():
            bg_color = QColor(255, 255, 255, int(255 * opacity))
        else:
            bg_color = QColor(0, 0, 0, int(255 * opacity))
        painter.fillPath(path, bg_color)

        # Draw text
        painter.setPen(QColor(theme.text_primary))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self._text)

        painter.end()
