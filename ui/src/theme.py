"""Centralized theme system with glassmorphism styling.

Provides light and dark themes with consistent colors, glass effects,
and styling utilities for the entire application.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple

from PySide6.QtGui import QColor


class ThemeMode(Enum):
    """Available theme modes."""

    LIGHT = "light"
    DARK = "dark"


@dataclass
class GlassStyle:
    """Glassmorphism styling parameters."""

    background_color: str  # Base color for glass background
    background_opacity: int  # 0-255 opacity value
    blur_radius: int  # Blur effect radius in pixels
    border_color: str  # Border color (with alpha)
    border_width: int  # Border width in pixels
    corner_radius: int  # Border radius for rounded corners
    shadow_blur: int  # Drop shadow blur radius
    shadow_offset_y: int  # Shadow vertical offset
    shadow_color: str  # Shadow color (with alpha)


@dataclass
class ThemeColors:
    """Complete theme color palette."""

    # Background colors
    background_primary: str  # Main background / gradient start
    background_secondary: str  # Gradient end
    background_tertiary: str  # Card/surface backgrounds

    # Text colors
    text_primary: str  # Main text color
    text_secondary: str  # Secondary/muted text
    text_muted: str  # Very subtle text
    text_inverse: str  # Text on accent backgrounds

    # Accent colors
    accent_primary: str  # Primary accent (buttons, highlights)
    accent_secondary: str  # Secondary accent
    accent_success: str  # Success/positive states
    accent_warning: str  # Warning states
    accent_error: str  # Error/danger states

    # Special colors
    card_background: str  # Semi-transparent card background
    nav_background: str  # Navigation bar background
    separator_color: str  # Divider/separator lines

    # Glass styling
    glass: GlassStyle


# Light Theme - Soft pastel gradient (purple/pink/blue)
LIGHT_THEME = ThemeColors(
    # Backgrounds - soft pastel gradient
    background_primary="#e0d4f7",  # Light lavender
    background_secondary="#d4e7f7",  # Light sky blue
    background_tertiary="#f5f5f7",  # Off-white

    # Text - dark for contrast
    text_primary="#1a1a2e",  # Near black
    text_secondary="#4a4a6a",  # Dark gray
    text_muted="#7a7a9a",  # Medium gray
    text_inverse="#ffffff",  # White

    # Accents - vibrant colors
    accent_primary="#7c5ce7",  # Purple
    accent_secondary="#4a90d9",  # Blue
    accent_success="#00c853",  # Green
    accent_warning="#ffab00",  # Amber
    accent_error="#ff5252",  # Red

    # Special
    card_background="rgba(255, 255, 255, 0.75)",
    nav_background="rgba(255, 255, 255, 0.85)",
    separator_color="rgba(0, 0, 0, 0.1)",

    # Glass effect - white frosted glass
    glass=GlassStyle(
        background_color="#ffffff",
        background_opacity=200,  # ~78% opacity
        blur_radius=20,
        border_color="rgba(255, 255, 255, 0.9)",
        border_width=1,
        corner_radius=20,
        shadow_blur=25,
        shadow_offset_y=8,
        shadow_color="rgba(0, 0, 0, 0.15)",
    ),
)


# Dark Theme - Dark background with gradient accents
DARK_THEME = ThemeColors(
    # Backgrounds - deep dark blues
    background_primary="#0a0a14",  # Very dark blue-black
    background_secondary="#141428",  # Dark blue
    background_tertiary="#1e1e3c",  # Slightly lighter dark

    # Text - light for contrast
    text_primary="#f0f0f5",  # Near white
    text_secondary="#b0b0c8",  # Light gray
    text_muted="#6a6a8a",  # Medium gray
    text_inverse="#1a1a2e",  # Dark

    # Accents - vibrant neon-ish colors
    accent_primary="#9d7aff",  # Light purple
    accent_secondary="#5aa8ff",  # Bright blue
    accent_success="#4ade80",  # Bright green
    accent_warning="#fbbf24",  # Bright amber
    accent_error="#f87171",  # Bright red

    # Special
    card_background="rgba(30, 30, 60, 0.75)",
    nav_background="rgba(20, 20, 40, 0.9)",
    separator_color="rgba(255, 255, 255, 0.1)",

    # Glass effect - dark frosted glass
    glass=GlassStyle(
        background_color="#1e1e3c",
        background_opacity=180,  # ~70% opacity
        blur_radius=20,
        border_color="rgba(255, 255, 255, 0.15)",
        border_width=1,
        corner_radius=20,
        shadow_blur=30,
        shadow_offset_y=8,
        shadow_color="rgba(0, 0, 0, 0.5)",
    ),
)


class ThemeManager:
    """Singleton theme manager for global theme access.

    Usage:
        # Set theme mode
        ThemeManager.set_mode(ThemeMode.LIGHT)

        # Get current theme
        theme = ThemeManager.get_theme()
        color = theme.text_primary
    """

    _current_theme: ThemeColors = DARK_THEME
    _mode: ThemeMode = ThemeMode.DARK
    _callbacks: list = []

    @classmethod
    def set_mode(cls, mode: ThemeMode) -> None:
        """Set the current theme mode.

        Args:
            mode: ThemeMode.LIGHT or ThemeMode.DARK
        """
        cls._mode = mode
        cls._current_theme = LIGHT_THEME if mode == ThemeMode.LIGHT else DARK_THEME
        # Notify listeners
        for callback in cls._callbacks:
            callback(cls._current_theme)

    @classmethod
    def get_theme(cls) -> ThemeColors:
        """Get the current theme colors.

        Returns:
            Current ThemeColors instance.
        """
        return cls._current_theme

    @classmethod
    def get_mode(cls) -> ThemeMode:
        """Get the current theme mode.

        Returns:
            Current ThemeMode.
        """
        return cls._mode

    @classmethod
    def is_dark(cls) -> bool:
        """Check if dark mode is active.

        Returns:
            True if dark mode is active.
        """
        return cls._mode == ThemeMode.DARK

    @classmethod
    def on_theme_changed(cls, callback) -> None:
        """Register a callback for theme changes.

        Args:
            callback: Function that takes ThemeColors as argument.
        """
        cls._callbacks.append(callback)

    @classmethod
    def get_gradient_css(cls) -> str:
        """Get CSS gradient for background.

        Returns:
            CSS qlineargradient string.
        """
        theme = cls._current_theme
        return f"""
            qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {theme.background_primary},
                stop:1 {theme.background_secondary}
            )
        """

    @classmethod
    def get_glass_stylesheet(cls, extra_styles: str = "") -> str:
        """Get stylesheet for glass card effect.

        Args:
            extra_styles: Additional CSS to include.

        Returns:
            Qt stylesheet string.
        """
        theme = cls._current_theme
        glass = theme.glass
        return f"""
            background-color: {theme.card_background};
            border: {glass.border_width}px solid {glass.border_color};
            border-radius: {glass.corner_radius}px;
            {extra_styles}
        """

    @classmethod
    def parse_rgba(cls, color_str: str) -> Tuple[int, int, int, int]:
        """Parse rgba string to tuple.

        Args:
            color_str: Color string like 'rgba(255, 255, 255, 0.5)' or '#ffffff'

        Returns:
            Tuple of (r, g, b, a) with a as 0-255.
        """
        if color_str.startswith("rgba"):
            # Parse rgba(r, g, b, a) format
            inner = color_str[5:-1]  # Remove 'rgba(' and ')'
            parts = [p.strip() for p in inner.split(",")]
            r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
            a = int(float(parts[3]) * 255)
            return (r, g, b, a)
        elif color_str.startswith("#"):
            # Parse hex color
            color = QColor(color_str)
            return (color.red(), color.green(), color.blue(), 255)
        else:
            # Try as QColor name
            color = QColor(color_str)
            return (color.red(), color.green(), color.blue(), 255)

    @classmethod
    def get_qcolor(cls, color_str: str) -> QColor:
        """Convert color string to QColor.

        Args:
            color_str: Color string (hex, rgba, or name)

        Returns:
            QColor instance.
        """
        r, g, b, a = cls.parse_rgba(color_str)
        return QColor(r, g, b, a)
