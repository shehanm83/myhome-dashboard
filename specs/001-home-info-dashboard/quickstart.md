# Quickstart Guide: Home Information Dashboard

**Feature Branch**: `001-home-info-dashboard`
**Date**: 2025-12-25

---

## Overview

The Home Information Dashboard (HID) is a two-device system:
1. **Backend (Pi 4)**: Aggregates data from Google Calendar, weather API, and sensors
2. **UI (Pi Zero W)**: Displays information on a touchscreen in kiosk mode

---

## Prerequisites

### Hardware
- Raspberry Pi 4 (2GB+ RAM) - Backend
- Raspberry Pi Zero W/2 W - UI Display
- 7" or 10" touchscreen display (Official Pi display recommended)
- HC-SR501 PIR motion sensor
- Temperature sensor (DHT22 or similar)
- MicroSD cards (16GB+ each)

### Software
- Raspberry Pi OS Bookworm (64-bit for Pi 4, 32-bit Lite for Pi Zero)
- Python 3.11+
- Git

### Accounts & API Access
- Google Cloud project with Calendar API enabled
- OAuth 2.0 credentials (Desktop app type)

---

## Quick Setup

### 1. Clone Repository (Both Devices)

```bash
git clone https://github.com/your-org/homedashboard.git
cd homedashboard
```

### 2. Backend Setup (Raspberry Pi 4)

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy example config
cp config.example.yaml config.yaml

# Edit configuration
nano config.yaml
```

**config.yaml** minimal setup:
```yaml
server:
  host: 0.0.0.0
  port: 8000

google_calendar:
  credentials_file: credentials.json
  token_file: token.json

weather:
  latitude: 37.7749
  longitude: -122.4194

database:
  path: ./data/dashboard.db
```

**Setup Google Calendar OAuth:**
1. Place `credentials.json` from Google Cloud Console in `backend/`
2. Run: `python -m src.services.calendar_sync --setup`
3. Complete OAuth flow in browser
4. Token saved to `token.json`

**Start Backend:**
```bash
# Development
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

# Production (systemd service)
sudo cp deploy/homedashboard-backend.service /etc/systemd/system/
sudo systemctl enable homedashboard-backend
sudo systemctl start homedashboard-backend
```

### 3. UI Setup (Raspberry Pi Zero W)

```bash
cd ui

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy example config
cp config.example.yaml config.yaml

# Edit configuration
nano config.yaml
```

**config.yaml** minimal setup:
```yaml
backend:
  url: http://192.168.1.100:8000/api  # Pi 4 IP address
  timeout_seconds: 5

display:
  density: standard  # or 'compact'
  inactivity_timeout: 120

presence:
  gpio_pin: 17
  timeout_seconds: 30

brightness:
  ambient: 20
  active: 180
```

**Wire PIR Sensor:**
```
HC-SR501 VCC  → Pin 2 (5V)
HC-SR501 OUT  → Pin 11 (GPIO 17)
HC-SR501 GND  → Pin 6 (GND)
```

**Start UI:**
```bash
# Development (with X11)
python -m src.main

# Production (EGLFS, no desktop)
export QT_QPA_PLATFORM=eglfs
python -m src.main
```

**Auto-start on Boot:**
```bash
sudo cp deploy/homedashboard-ui.service /etc/systemd/system/
sudo systemctl enable homedashboard-ui
sudo systemctl start homedashboard-ui
```

---

## Development Workflow

### Running Tests

**Backend:**
```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

**UI:**
```bash
cd ui
source venv/bin/activate
pytest tests/ -v --qt-api=pyside6
```

### Code Structure

```
homedashboard/
├── backend/
│   ├── src/
│   │   ├── api/          # FastAPI routes
│   │   ├── models/       # SQLAlchemy models
│   │   └── services/     # Business logic
│   └── tests/
├── ui/
│   ├── src/
│   │   ├── views/        # Qt screens
│   │   ├── components/   # Reusable widgets
│   │   ├── services/     # API client, caching
│   │   └── controllers/  # Navigation, brightness
│   └── tests/
└── specs/                # Documentation
```

### API Documentation

With backend running:
- Swagger UI: http://192.168.1.100:8000/docs
- ReDoc: http://192.168.1.100:8000/redoc
- OpenAPI JSON: http://192.168.1.100:8000/openapi.json

---

## Key Commands

| Task | Command |
|------|---------|
| Start backend (dev) | `uvicorn src.api.main:app --reload` |
| Start UI (dev) | `python -m src.main` |
| Run backend tests | `pytest tests/ -v` |
| Run UI tests | `pytest tests/ -v --qt-api=pyside6` |
| View logs | `journalctl -u homedashboard-backend -f` |
| Check API health | `curl http://localhost:8000/api/health` |
| Sync calendar now | `python -m src.services.calendar_sync --sync` |

---

## Troubleshooting

### Backend Issues

**Google Calendar auth fails:**
```bash
# Remove old token and re-authenticate
rm token.json
python -m src.services.calendar_sync --setup
```

**Database errors:**
```bash
# Reset database
rm data/dashboard.db
python -m src.models.init_db
```

### UI Issues

**Display not showing:**
```bash
# Check EGLFS is working
export QT_QPA_PLATFORM=eglfs
python -c "from PySide6.QtWidgets import QApplication; app = QApplication([])"
```

**PIR sensor not detecting:**
```bash
# Test GPIO directly
python -c "from gpiozero import MotionSensor; pir = MotionSensor(17); pir.wait_for_motion(); print('Motion!')"
```

**Brightness not changing:**
```bash
# Check backlight control
cat /sys/class/backlight/rpi_backlight/brightness
echo 100 | sudo tee /sys/class/backlight/rpi_backlight/brightness
```

### Network Issues

**UI can't reach backend:**
```bash
# From Pi Zero, test connection
curl http://192.168.1.100:8000/api/health

# Check firewall on Pi 4
sudo ufw allow 8000/tcp
```

---

## Next Steps

1. **Configure weather location** in `config.yaml`
2. **Set up protected views** with PINs via API
3. **Customize display density** (compact/standard)
4. **Configure night mode** schedule
5. **Add notes/reminders** via phone/laptop

See [spec.md](./spec.md) for full feature requirements.
