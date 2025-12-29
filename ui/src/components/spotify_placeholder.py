"""Spotify integration placeholder widget.

This is a UI placeholder panel for future Spotify integration.
"""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from src.components.glass_card import GlassCard
from src.theme import ThemeManager


class SpotifyPlaceholder(QWidget):
    """Simple placeholder card for Spotify integration."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._card = GlassCard(padding=22)
        layout.addWidget(self._card)

        card_layout = QVBoxLayout(self._card.content_widget)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(8)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._title = QLabel("Spotify")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        self._title.setFont(title_font)

        self._subtitle = QLabel("Integration coming soon")
        subtitle_font = QFont()
        subtitle_font.setPointSize(12)
        self._subtitle.setFont(subtitle_font)

        card_layout.addWidget(self._title)
        card_layout.addWidget(self._subtitle)

        self._apply_theme(ThemeManager.get_theme())
        ThemeManager.on_theme_changed(self._apply_theme)

        self.setMinimumHeight(220)

    def _apply_theme(self, theme) -> None:
        self._title.setStyleSheet(f"color: {theme.text_primary}; background: transparent;")
        self._subtitle.setStyleSheet(
            f"color: {theme.text_secondary}; background: transparent;"
        )
