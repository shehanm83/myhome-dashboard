"""Analog clock widget.

Theme-aware analog clock intended for the Today view side panel.
"""

from __future__ import annotations

from datetime import datetime
from math import cos, pi, sin
from typing import Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QPainter, QPen
from PySide6.QtWidgets import QVBoxLayout, QWidget

from src.components.glass_card import GlassCard
from src.theme import ThemeManager


class _AnalogClockFace(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        ThemeManager.on_theme_changed(lambda _theme: self.update())

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        theme = ThemeManager.get_theme()

        w = self.width()
        h = self.height()
        size = int(min(w, h) * 0.9)
        cx = w // 2
        cy = h // 2
        radius = max(10, size // 2)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Face
        face = QColor(theme.background_tertiary)
        face.setAlpha(160)
        painter.setBrush(QBrush(face))
        painter.setPen(QPen(ThemeManager.get_qcolor(theme.separator_color), 2))
        painter.drawEllipse(cx - radius, cy - radius, radius * 2, radius * 2)

        # Ticks
        painter.setPen(QPen(ThemeManager.get_qcolor(theme.text_muted), 2))
        for i in range(60):
            ang = (i / 60.0) * 2 * pi
            outer = radius - 10
            inner = outer - (14 if i % 5 == 0 else 7)
            x1 = cx + int(cos(ang - pi / 2) * inner)
            y1 = cy + int(sin(ang - pi / 2) * inner)
            x2 = cx + int(cos(ang - pi / 2) * outer)
            y2 = cy + int(sin(ang - pi / 2) * outer)
            painter.drawLine(x1, y1, x2, y2)

        now = datetime.now()
        sec = now.second
        minute = now.minute + sec / 60.0
        hour = (now.hour % 12) + minute / 60.0

        def draw_hand(angle_frac: float, length: float, width: int, color: str) -> None:
            ang = angle_frac * 2 * pi
            x = cx + int(cos(ang - pi / 2) * (radius * length))
            y = cy + int(sin(ang - pi / 2) * (radius * length))
            painter.setPen(
                QPen(
                    ThemeManager.get_qcolor(color),
                    width,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                )
            )
            painter.drawLine(cx, cy, x, y)

        draw_hand(hour / 12.0, 0.55, 6, theme.text_primary)
        draw_hand(minute / 60.0, 0.75, 4, theme.text_primary)
        draw_hand(sec / 60.0, 0.82, 2, theme.accent_secondary)

        # Center dot
        painter.setBrush(QBrush(ThemeManager.get_qcolor(theme.accent_secondary)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(cx - 5, cy - 5, 10, 10)

        painter.end()


class AnalogClockWidget(QWidget):
    """Analog clock widget in a glass card."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._card = GlassCard(padding=18)
        layout.addWidget(self._card)

        face_layout = QVBoxLayout(self._card.content_widget)
        face_layout.setContentsMargins(0, 0, 0, 0)
        face_layout.addWidget(_AnalogClockFace())

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self.update)
        self._timer.start()

        self.setMinimumHeight(280)
