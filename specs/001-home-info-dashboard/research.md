# Research: Home Information Dashboard

**Feature Branch**: `001-home-info-dashboard`
**Date**: 2025-12-25
**Status**: Complete

## Executive Summary

This research addresses key technology decisions for building the Home Information Dashboard (HID). All critical unknowns have been resolved with recommended solutions.

---

## 1. PySide6/Qt6 on Raspberry Pi Zero W

### Decision: PySide6 with Qt5 fallback consideration

### Rationale
PySide6 is marginally viable on Pi Zero W (512MB RAM, single-core ARM11) but challenging. Key constraints:
- No pre-built wheels for ARMv6 (requires cross-compilation)
- Qt6 memory footprint: 220-300MB RAM
- Library compatibility issues with Raspberry Pi OS Bookworm

### Alternatives Considered
| Option | Viability | Notes |
|--------|-----------|-------|
| PySide6 (Qt6) | Challenging | No ARMv6 wheels, high memory |
| PyQt5 (Qt5) | Good | Better embedded support, smaller footprint |
| PyGame | Good | Lightweight, direct framebuffer |
| Tkinter | Good | Minimal memory footprint |

### Best Practices for Smooth Rendering
1. **Use EGLFS** - bypass X11 for direct framebuffer rendering
2. **Enable threaded render loop**: `QSG_RENDER_LOOP=threaded`
3. **Use QStackedWidget** for preloaded screens (instant switching)
4. **Background threading** with QThreadPool for non-blocking UI
5. **Target 30fps** instead of 60fps for power savings
6. **Use opaque images** (avoid alpha channels)

### Threading Pattern (Recommended)
```python
from PySide6.QtCore import QRunnable, QThreadPool, Signal, QObject

class WorkerSignals(QObject):
    finished = Signal(object)
    error = Signal(str)

class DataFetcher(QRunnable):
    def __init__(self, url):
        super().__init__()
        self.signals = WorkerSignals()

    def run(self):
        data = fetch_data()
        self.signals.finished.emit(data)
```

### Recommendation
Start with PySide6 targeting Pi Zero 2 W (ARMv8 64-bit). Have PyQt5 as fallback for Pi Zero W. Use EGLFS platform plugin without desktop environment.

---

## 2. Google Calendar API Integration

### Decision: User OAuth 2.0 with google-api-python-client

### Rationale
- Service accounts cannot access personal `@gmail.com` calendars
- User OAuth works with family members' personal calendars
- Official library is well-maintained with built-in retry logic
- Free tier: 1,000,000 queries/day (far exceeds ~150-300 calls needed)

### Alternatives Considered
| Library | Status | Recommendation |
|---------|--------|----------------|
| google-api-python-client | Official, active | **Use this** |
| gcsa | Community, wrapper | Avoid for production |

### Implementation Pattern
```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Use incremental sync with syncToken
def sync_calendar(service, calendar_id, sync_token=None):
    params = {'calendarId': calendar_id, 'singleEvents': True}
    if sync_token:
        params['syncToken'] = sync_token
    else:
        params['timeMin'] = datetime.utcnow().isoformat() + 'Z'

    response = service.events().list(**params).execute()
    return response.get('items', []), response.get('nextSyncToken')
```

### Error Handling
- Use exponential backoff for 403/429/5xx errors
- Handle 410 (syncToken expired) with full resync
- Add 25% jitter to polling interval to prevent burst traffic

### Recommendation
Use `google-api-python-client` with User OAuth 2.0, incremental sync via syncToken, and 5-minute polling interval with jitter.

---

## 3. Weather API

### Decision: Open-Meteo API

### Rationale
Open-Meteo is the best choice for a home dashboard:
1. **No API key required** - no registration or credit card needed
2. **10,000 calls/day** - massive headroom for 48 calls/day (30-min polling)
3. **7-16 day forecasts** - better than alternatives on free tier
4. **Sub-10ms response times** - excellent performance
5. **Official Python library** with caching support

### Alternatives Considered
| API | Free Calls/Day | API Key | Forecast Days | Recommendation |
|-----|----------------|---------|---------------|----------------|
| Open-Meteo | 10,000 | No | 7-16 | **Primary choice** |
| OpenWeatherMap | 1,000 | Yes (+ credit card) | 8 | Backup option |
| WeatherAPI.com | 33,000 | Yes | 3 | Limited forecast |
| NWS API | Unlimited | No | 7 | US only |

### Implementation
```python
import openmeteo_requests
import requests_cache
from retry_requests import retry

cache_session = requests_cache.CachedSession('.cache', expire_after=1800)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

def get_weather(lat, lon):
    params = {
        "latitude": lat, "longitude": lon,
        "current": ["temperature_2m", "weather_code"],
        "daily": ["temperature_2m_max", "temperature_2m_min", "weather_code"],
        "forecast_days": 5
    }
    return openmeteo.weather_api(
        "https://api.open-meteo.com/v1/forecast",
        params=params
    )[0]
```

### Recommendation
Use Open-Meteo with `openmeteo-requests` library, 30-minute caching, and retry logic.

---

## 4. PIR Motion Sensor Integration

### Decision: HC-SR501 sensor with gpiozero library

### Rationale
- HC-SR501 has adjustable sensitivity and delay (essential for living room tuning)
- gpiozero provides high-level `MotionSensor` class with built-in debouncing
- Active maintenance and Raspberry Pi Foundation support

### Sensor Comparison
| Sensor | Range | Adjustable | Size | Recommendation |
|--------|-------|------------|------|----------------|
| HC-SR501 | 3-7m | Yes (sensitivity + delay) | 32x24mm | **Primary choice** |
| AM312 | 3-5m | No | 10x8mm | Compact alternative |
| SR602 | 3-5m | Limited | 10x8mm | Compact alternative |

### GPIO Library Comparison
| Library | Ease of Use | Pi 5 Support | Recommendation |
|---------|-------------|--------------|----------------|
| gpiozero | Highest | Yes | **Use this** |
| RPi.GPIO | Medium | No | Legacy |
| pigpio | Medium | No | Legacy |

### Wiring
```
HC-SR501 VCC  → Pi Zero W Pin 2 (5V)
HC-SR501 OUT  → Pi Zero W Pin 11 (GPIO 17)
HC-SR501 GND  → Pi Zero W Pin 6 (GND)
```

### Implementation Pattern
```python
from gpiozero import MotionSensor
from PySide6.QtCore import QObject, Signal

class PresenceDetector(QObject):
    presence_detected = Signal()
    presence_lost = Signal()

    def __init__(self, gpio_pin=17, timeout_seconds=30):
        super().__init__()
        self.pir = MotionSensor(
            gpio_pin,
            queue_len=5,      # Light smoothing
            sample_rate=10,   # Default polling rate
            threshold=0.6     # Slightly above default
        )
        self.pir.when_motion = self._handle_motion
        self.pir.when_no_motion = self._handle_no_motion
```

### Hardware Configuration
- **Sensitivity**: Middle position (adjust based on room)
- **Time delay**: Minimum (fully counter-clockwise)
- **Jumper**: H position (repeatable trigger mode)
- **Warm-up**: Wait 60 seconds after power-on

### Recommendation
Use HC-SR501 with gpiozero's `MotionSensor` class, 30-second timeout before ambient mode, and debouncing with queue_len=5.

---

## 5. Display Brightness Control

### Decision: rpi-backlight for official display, xrandr/ddcutil for HDMI

### Implementation
```python
# For Official Raspberry Pi 7" Display
from rpi_backlight import Backlight

backlight = Backlight()
backlight.brightness = 70  # 0-100%

# Or direct sysfs access
def set_brightness(level: int):  # 0-255
    with open('/sys/class/backlight/rpi_backlight/brightness', 'w') as f:
        f.write(str(level))

# For HDMI monitors
import subprocess
def set_hdmi_brightness(percent: int):
    subprocess.run(['ddcutil', 'setvcp', '10', str(percent)])
```

### Brightness Levels
- Ambient mode: 10-20 (out of 255 for official display)
- Active mode: 150-180 (out of 255)

---

## Technology Stack Summary

| Component | Technology | Version/Details |
|-----------|------------|-----------------|
| UI Framework | PySide6 (Qt6) | With Qt5/PyQt5 fallback |
| Backend Framework | FastAPI | Python 3.11 |
| Database | SQLite | Backend only |
| Calendar API | Google Calendar | google-api-python-client |
| Weather API | Open-Meteo | openmeteo-requests |
| GPIO Library | gpiozero | MotionSensor class |
| PIR Sensor | HC-SR501 | GPIO 17 |
| Brightness Control | rpi-backlight | For official display |
| Platform Plugin | EGLFS | Direct framebuffer |
| Testing | pytest | pytest-qt for UI |

---

## Dependencies (requirements.txt)

### Backend
```
fastapi>=0.104.0
uvicorn>=0.24.0
sqlalchemy>=2.0.0
pydantic>=2.0.0
google-api-python-client>=2.100.0
google-auth-httplib2>=0.1.1
google-auth-oauthlib>=1.1.0
openmeteo-requests>=1.0.0
requests-cache>=1.1.0
retry-requests>=2.0.0
httpx>=0.25.0
pytest>=7.4.0
```

### UI
```
PySide6>=6.6.0
gpiozero>=2.0.0
rpi-backlight>=2.0.0
requests>=2.31.0
pytest>=7.4.0
pytest-qt>=4.2.0
```

---

## Sources

- [PySide6 on Raspberry Pi - TongKL Blog](https://tongkl.com/cross-compiling-qt6-pyside6-for-raspi-4/)
- [Qt Quick Performance Considerations](https://doc.qt.io/qt-6/qtquick-performance.html)
- [Google Calendar API Python Quickstart](https://developers.google.com/workspace/calendar/api/quickstart/python)
- [Google Calendar API Sync Guide](https://developers.google.com/workspace/calendar/api/guides/sync)
- [Open-Meteo Official Documentation](https://open-meteo.com/)
- [gpiozero MotionSensor Documentation](https://gpiozero.readthedocs.io/en/stable/api_input.html)
- [HC-SR501 PIR Motion Detection - Peppe8o](https://peppe8o.com/raspberry-pi-pir-hc-sr501-motion-detection/)
- [rpi-backlight on PyPI](https://pypi.org/project/rpi-backlight/)
