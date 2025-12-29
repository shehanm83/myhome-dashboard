"""Screenshot-style Today view.

This view is intentionally designed to closely match ui-idea/weatherscn.jpg:
- 3-column layout
- Left: hero weather + weekly forecast
- Middle: today's calendar
- Right: analog clock (top) + spotify placeholder (bottom)

The implementation uses custom widgets rather than reusing the older list/forecast components.
"""

import logging
from datetime import datetime, timezone
from math import cos, pi, sin
from pathlib import Path
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from src.components.weather_icon import WeatherIcon
from src.services.api_client import APIClient
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


WEATHER_BACKGROUNDS_DIR = (
    Path(__file__).parent.parent.parent / "assets" / "weather" / "backgrounds"
)


class _Card(QFrame):
    def __init__(
        self,
        background: str,
        radius: int = 28,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("refCard")
        self._radius = radius
        self.set_background(background)

    def set_background(self, background: str, background_image_path: Optional[Path] = None) -> None:
        image_css = ""
        if background_image_path and background_image_path.exists():
            image_css = (
                f"background-image: url({background_image_path.as_posix()});\n"
                "background-position: center;\n"
                "background-repeat: no-repeat;\n"
                "background-origin: content;\n"
            )

        self.setStyleSheet(
            f"""
            QFrame#refCard {{
                background-color: {background};
                border-radius: {self._radius}px;
                {image_css}
            }}
            """
        )


class _AnalogClockFace(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self.update)
        self._timer.start()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        theme = ThemeManager.get_theme()

        w = self.width()
        h = self.height()
        size = int(min(w, h) * 0.94)
        cx, cy = w // 2, h // 2
        r = max(10, size // 2)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Modern face: clean fill + subtle border
        painter.setBrush(QColor("#ffffff"))
        painter.setPen(QPen(QColor("#d9d9d9"), 2))
        painter.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        painter.setPen(QPen(QColor("#bdbdbd"), 2))
        for i in range(60):
            ang = (i / 60.0) * 2 * pi
            outer = r - 10
            inner = outer - (16 if i % 5 == 0 else 8)
            x1 = cx + int(cos(ang - pi / 2) * inner)
            y1 = cy + int(sin(ang - pi / 2) * inner)
            x2 = cx + int(cos(ang - pi / 2) * outer)
            y2 = cy + int(sin(ang - pi / 2) * outer)
            painter.drawLine(x1, y1, x2, y2)

        # Roman numerals
        romans = [
            "XII",
            "I",
            "II",
            "III",
            "IV",
            "V",
            "VI",
            "VII",
            "VIII",
            "IX",
            "X",
            "XI",
        ]
        numeral_font = QFont("Segoe UI", max(10, int(r * 0.11)), QFont.Weight.DemiBold)
        painter.setFont(numeral_font)
        painter.setPen(QPen(QColor(theme.text_primary), 2))
        for hour_index in range(12):
            ang = (hour_index / 12.0) * 2 * pi
            tx = cx + int(cos(ang - pi / 2) * (r * 0.78))
            ty = cy + int(sin(ang - pi / 2) * (r * 0.78))
            text = romans[hour_index]
            # Center the text by drawing into a small rect
            rect_w = int(r * 0.34)
            rect_h = int(r * 0.22)
            painter.drawText(
                tx - rect_w // 2,
                ty - rect_h // 2,
                rect_w,
                rect_h,
                int(Qt.AlignmentFlag.AlignCenter),
                text,
            )

        now = datetime.now()
        sec = now.second
        minute = now.minute + sec / 60.0
        hour = (now.hour % 12) + minute / 60.0

        def draw_hand(angle_frac: float, length: float, width: int, color: str) -> None:
            ang = angle_frac * 2 * pi
            x = cx + int(cos(ang - pi / 2) * (r * length))
            y = cy + int(sin(ang - pi / 2) * (r * length))
            painter.setPen(
                QPen(
                    QColor(color),
                    width,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                )
            )
            painter.drawLine(cx, cy, x, y)

        # Dark hands + subtle accent second hand
        draw_hand(hour / 12.0, 0.52, 6, theme.text_primary)
        draw_hand(minute / 60.0, 0.74, 4, theme.text_primary)
        draw_hand(sec / 60.0, 0.80, 2, "#ffcb00")

        painter.setBrush(QColor("#ffcb00"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(cx - 5, cy - 5, 10, 10)
        painter.end()


class _HeroWeatherCard(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._data: Optional[Dict[str, Any]] = None

        self._card = _Card(background="#fcf38a", radius=34)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._card)

        card_layout = QVBoxLayout(self._card)
        card_layout.setContentsMargins(26, 24, 26, 24)
        card_layout.setSpacing(14)

        header = QHBoxLayout()
        header.setSpacing(10)

        self._location = QLabel("Weather")
        self._location.setFont(QFont("Segoe UI", 14, QFont.Weight.DemiBold))
        self._location.setStyleSheet("color: #081830;")
        header.addWidget(self._location)

        header.addStretch()

        self._date = QLabel(datetime.now().strftime("%a, %d %b"))
        self._date.setFont(QFont("Segoe UI", 11))
        self._date.setStyleSheet("color: #081830;")
        header.addWidget(self._date)

        card_layout.addLayout(header)

        middle = QHBoxLayout()
        middle.setSpacing(14)

        left_stack = QVBoxLayout()
        left_stack.setSpacing(6)

        self._temp = QLabel("--°")
        self._temp.setFont(QFont("Segoe UI", 64, QFont.Weight.Bold))
        self._temp.setStyleSheet("color: #081830;")
        left_stack.addWidget(self._temp)

        self._desc = QLabel("--")
        self._desc.setFont(QFont("Segoe UI", 14))
        self._desc.setStyleSheet("color: #081830;")
        left_stack.addWidget(self._desc)

        self._meta = QLabel("--")
        self._meta.setFont(QFont("Segoe UI", 11))
        self._meta.setStyleSheet("color: #081830;")
        left_stack.addWidget(self._meta)

        left_stack.addStretch()
        middle.addLayout(left_stack, stretch=3)

        self._icon = WeatherIcon(condition="unknown", size=168)
        middle.addWidget(self._icon, stretch=2, alignment=Qt.AlignmentFlag.AlignRight)

        card_layout.addLayout(middle, stretch=1)

        self.setMinimumHeight(420)

    def set_weather(self, current: Optional[Dict[str, Any]]) -> None:
        self._data = current
        if not current:
            self._temp.setText("--°")
            self._desc.setText("No data")
            self._meta.setText("--")
            self._icon.set_condition("unknown")
            self._card.set_background("#fcf38a", WEATHER_BACKGROUNDS_DIR / "cloudy.svg")
            return
        t = current.get("temperature")
        self._temp.setText(f"{t:.0f}°" if isinstance(t, (int, float)) else "--°")
        condition = (current.get("condition") or "unknown")
        is_day = current.get("is_day", True)
        self._icon.set_condition(str(condition), is_day)
        self._desc.setText(current.get("condition_text") or str(condition).replace("_", " ").title())

        # Update text colors based on day/night
        text_color = "#081830" if is_day else "#f0f0f0"
        self._temp.setStyleSheet(f"color: {text_color};")
        self._desc.setStyleSheet(f"color: {text_color};")
        self._meta.setStyleSheet(f"color: {text_color};")

        # Decorative background image (generated in-repo SVGs)
        cond = str(condition).lower()
        # Use night variants and darker background when it's nighttime
        if is_day:
            bg = "clear.svg"
            bg_color = "#fcf38a"  # Warm yellow for daytime
        else:
            bg = "clear_night.svg"
            bg_color = "#1a1a3e"  # Dark blue for nighttime

        if any(k in cond for k in ("rain", "drizzle", "freezing_rain")):
            bg = "rain.svg"
            bg_color = "#6b8ba4" if is_day else "#2d3a4a"
        elif "snow" in cond:
            bg = "snow.svg"
            bg_color = "#e8f4f8" if is_day else "#3a4a5a"
        elif any(k in cond for k in ("overcast", "fog", "cloud")):
            bg = "cloudy.svg"
            bg_color = "#b8c6d4" if is_day else "#3a4a5a"

        self._card.set_background(bg_color, WEATHER_BACKGROUNDS_DIR / bg)

        humidity = current.get("humidity")
        wind = current.get("wind_speed")
        parts: List[str] = []
        if isinstance(humidity, int):
            parts.append(f"Humidity {humidity}%")
        if isinstance(wind, (int, float)):
            parts.append(f"Wind {wind:.0f} km/h")
        self._meta.setText("  •  ".join(parts) if parts else "")


class _ForecastItem(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self._day = QLabel("--")
        self._day.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._day.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        self._day.setStyleSheet("color: #081830;")
        layout.addWidget(self._day)

        self._icon = WeatherIcon(condition="unknown", size=44)
        layout.addWidget(self._icon, alignment=Qt.AlignmentFlag.AlignCenter)

        self._temps = QLabel("-- / --")
        self._temps.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._temps.setFont(QFont("Segoe UI", 10))
        self._temps.setStyleSheet("color: #081830;")
        layout.addWidget(self._temps)

        self._cond = QLabel("--")
        self._cond.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._cond.setWordWrap(True)
        self._cond.setFont(QFont("Segoe UI", 9))
        self._cond.setStyleSheet("color: #7a8593;")
        layout.addWidget(self._cond)

        self.setFixedWidth(96)

    def set_data(self, day: str, condition: str, condition_text: str, tmax: Any, tmin: Any) -> None:
        self._day.setText(day)
        self._icon.set_condition(condition)
        self._cond.setText(condition_text)

        if isinstance(tmax, (int, float)) and isinstance(tmin, (int, float)):
            self._temps.setText(f"{tmax:.0f}° / {tmin:.0f}°")
        else:
            self._temps.setText("-- / --")


class _ForecastRow(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._card = _Card(background="#ffffff", radius=34)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._card)

        self._container = QHBoxLayout(self._card)
        self._container.setContentsMargins(18, 18, 18, 18)
        self._container.setSpacing(12)

        self._items: List[_ForecastItem] = []
        for _ in range(5):
            item = _ForecastItem()
            self._items.append(item)
            self._container.addWidget(item)

        self.setMinimumHeight(160)

    def set_forecast(self, forecast: List[Dict[str, Any]]) -> None:
        for i in range(len(self._items)):
            if i < len(forecast):
                f = forecast[i]
                date_str = (f.get("date") or "")
                try:
                    d = datetime.strptime(date_str, "%Y-%m-%d")
                    day_label = d.strftime("%a")
                except Exception:
                    day_label = "--"

                condition = str(f.get("condition") or "unknown")
                condition_text = f.get("condition_text") or condition.replace("_", " ").title()
                tmax = f.get("temp_max")
                tmin = f.get("temp_min")
                self._items[i].set_data(day_label, condition, str(condition_text), tmax, tmin)
            else:
                self._items[i].set_data("--", "unknown", "--", None, None)


class _CalendarCard(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._card = _Card(background="#f3f3f3", radius=34)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._card)

        card_layout = QVBoxLayout(self._card)
        card_layout.setContentsMargins(26, 24, 26, 24)
        card_layout.setSpacing(14)

        title = QLabel("Today's Calendar")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.DemiBold))
        title.setStyleSheet("color: #081830;")
        card_layout.addWidget(title)

        self._list = QVBoxLayout()
        self._list.setSpacing(10)
        card_layout.addLayout(self._list)
        card_layout.addStretch()

        self._empty = QLabel("No events")
        self._empty.setFont(QFont("Segoe UI", 12))
        self._empty.setStyleSheet("color: #7a8593;")
        self._list.addWidget(self._empty)

        self.setMinimumHeight(580)

    def set_events(self, events: List[Dict[str, Any]]) -> None:
        # clear
        while self._list.count():
            item = self._list.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not events:
            self._empty = QLabel("No events")
            self._empty.setFont(QFont("Segoe UI", 12))
            self._empty.setStyleSheet("color: #7a8593;")
            self._list.addWidget(self._empty)
            return

        for e in events[:8]:
            row = QFrame()
            row.setStyleSheet(
                "QFrame { background-color: #ffffff; border-radius: 18px; }"
            )
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(16, 12, 16, 12)
            row_layout.setSpacing(12)

            time = QLabel("--:--")
            time.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
            time.setStyleSheet("color: #081830;")
            start = e.get("start_time")
            if isinstance(start, str) and len(start) >= 16:
                time.setText(start[11:16])

            title = QLabel(e.get("title") or "Untitled")
            title.setFont(QFont("Segoe UI", 12))
            title.setStyleSheet("color: #081830;")

            row_layout.addWidget(time)
            row_layout.addWidget(title, stretch=1)
            self._list.addWidget(row)


class _SpotifyCard(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._card = _Card(background="#ffffff", radius=34)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._card)

        card_layout = QVBoxLayout(self._card)
        card_layout.setContentsMargins(26, 24, 26, 24)
        card_layout.setSpacing(8)

        title = QLabel("Spotify")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.DemiBold))
        title.setStyleSheet("color: #081830;")
        card_layout.addWidget(title)

        sub = QLabel("Integration coming soon")
        sub.setFont(QFont("Segoe UI", 12))
        sub.setStyleSheet("color: #7a8593;")
        card_layout.addWidget(sub)
        card_layout.addStretch()

        self.setMinimumHeight(260)


class _ClockCard(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._card = _Card(background="#fdf4f7", radius=34)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._card)

        card_layout = QVBoxLayout(self._card)
        # Smaller padding so the face fills the card
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(0)

        face = _AnalogClockFace()
        face.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        card_layout.addWidget(face, stretch=1)

        self.setMinimumHeight(340)


class TodayView(BaseView):
    data_refreshed = Signal()

    VIEW_NAME = "today"
    SHOW_NAV_BAR = True
    PAINT_GRADIENT_BACKGROUND = False

    REFRESH_INTERVAL_MS = 300000

    def __init__(
        self,
        api_client: Optional[APIClient] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self._api_client = api_client or APIClient()
        self._last_fetch_time: Optional[datetime] = None

        self._setup_ui()
        self._setup_refresh_timer()

        ThemeManager.on_theme_changed(lambda _t: self.update())

    def _setup_ui(self) -> None:
        # Replace the default content margins to match the reference density
        self.content_layout.setContentsMargins(24, 22, 24, 22)
        self.content_layout.setSpacing(18)

        # Solid background close to the screenshot
        self.setStyleSheet(
            "QWidget { background-color: #f1f1f2; }"
        )

        row = QHBoxLayout()
        row.setSpacing(18)

        # Left column
        left = QVBoxLayout()
        left.setSpacing(18)
        self._hero_weather = _HeroWeatherCard()
        self._forecast = _ForecastRow()
        left.addWidget(self._hero_weather, stretch=3)
        left.addWidget(self._forecast, stretch=1)
        row.addLayout(left, stretch=43)

        # Middle column
        middle = QVBoxLayout()
        middle.setSpacing(18)
        self._calendar = _CalendarCard()
        middle.addWidget(self._calendar)
        row.addLayout(middle, stretch=22)

        # Right column
        right = QVBoxLayout()
        right.setSpacing(18)
        self._clock = _ClockCard()
        self._spotify = _SpotifyCard()
        right.addWidget(self._clock, stretch=1)
        right.addWidget(self._spotify, stretch=1)
        row.addLayout(right, stretch=35)

        self.content_layout.addLayout(row, stretch=1)

    def _setup_refresh_timer(self) -> None:
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(self.REFRESH_INTERVAL_MS)
        self._refresh_timer.timeout.connect(self._refresh_data)

    def on_activated(self) -> None:
        self.set_nav_bar_current_view(self.VIEW_NAME)
        self._refresh_timer.start()
        self._refresh_data()

    def on_deactivated(self) -> None:
        self._refresh_timer.stop()

    def _refresh_data(self) -> None:
        self._api_client.get_weather_async(
            on_success=self._on_weather,
            on_error=lambda e: logger.error(f"Today(weather) failed: {e}"),
        )
        self._api_client.get_today_async(
            density="standard",
            on_success=self._on_today,
            on_error=lambda e: logger.error(f"Today(today) failed: {e}"),
        )

    def _on_weather(self, data: Dict[str, Any]) -> None:
        self._hero_weather.set_weather(data.get("current"))
        self._forecast.set_forecast(data.get("forecast", []))

    def _on_today(self, data: Dict[str, Any]) -> None:
        self._calendar.set_events(data.get("events", []))
        self._last_fetch_time = datetime.now(timezone.utc)
        self.data_refreshed.emit()
