# Home Dashboard UI

PySide6-based touchscreen interface for the Home Information Dashboard.

## Overview

This UI provides a touchscreen interface for Raspberry Pi displays featuring:
- Clock display with date
- Today view with calendar events and reminders
- Week and month calendar views
- Weather forecast display
- Notes management
- PIN-protected views

## Requirements

- Python 3.11+
- Raspberry Pi with display (tested on Pi 4 and Pi Zero W)
- PySide6 (Qt 6)
- Backend API running (see backend/README.md)

## Quick Start

### 1. Create Virtual Environment

```bash
cd ui
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Settings

```bash
cp config.example.yaml config.yaml
# Edit config.yaml with your settings
```

### 4. Run Development Mode

```bash
python -m src.main
```

## Configuration

Copy `config.example.yaml` to `config.yaml` and configure:

- **api.base_url**: Backend API URL (default: http://localhost:8000)
- **display.fullscreen**: Enable fullscreen mode
- **display.resolution**: Screen resolution (e.g., 1920x1080)
- **presence.enabled**: Enable PIR sensor for screen dimming
- **presence.gpio_pin**: GPIO pin for PIR sensor

## Display Platforms

### Desktop Development

```bash
python -m src.main
```

### Raspberry Pi with EGLFS (Framebuffer)

```bash
export QT_QPA_PLATFORM=eglfs
export QSG_RENDER_LOOP=threaded
python -m src.main
```

### Raspberry Pi with X11

```bash
export DISPLAY=:0
python -m src.main
```

## Production Deployment

### 1. Install Service

```bash
sudo cp deploy/homedashboard-ui.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable homedashboard-ui
sudo systemctl start homedashboard-ui
```

### 2. Check Status

```bash
sudo systemctl status homedashboard-ui
sudo journalctl -u homedashboard-ui -f
```

## Directory Structure

```
ui/
├── src/
│   ├── components/    # Reusable UI components
│   ├── controllers/   # Navigation and state management
│   ├── services/      # API client, caching, presence
│   ├── views/         # Screen views (Clock, Today, etc.)
│   └── main.py        # Application entry point
├── tests/
├── deploy/            # Deployment files
├── requirements.txt
└── config.example.yaml
```

## Features

### Navigation

- Swipe gestures for view switching
- Navigation bar with view icons
- Idle timeout returns to clock view

### Protected Views

Some views require PIN entry for access:
- Budget view
- Private notes

### Offline Support

- Cached data displayed when backend unavailable
- Staleness indicators show data age
- Automatic recovery when backend reconnects

### Performance

- Memory optimization for continuous operation
- QThreadPool for network operations
- Efficient Qt rendering

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| HID_CONFIG_PATH | Config file path | config.yaml |
| HID_LOG_LEVEL | Logging level | INFO |
| HID_LOG_JSON | JSON log format | false |
| QT_QPA_PLATFORM | Qt platform (xcb, eglfs) | auto |
| DISPLAY | X11 display | :0 |

## Testing

```bash
pytest
pytest --cov=src tests/
```

## Troubleshooting

### Display not working on Pi

1. Check display is connected and powered
2. Verify Qt platform: `echo $QT_QPA_PLATFORM`
3. For EGLFS, ensure user is in `video` and `render` groups
4. Check journalctl for errors: `journalctl -u homedashboard-ui -e`

### Touch not responding

1. Ensure user is in `input` group
2. Check touchscreen calibration
3. Verify evdev input devices: `ls /dev/input/`

### Backend connection issues

1. Verify backend is running: `curl http://localhost:8000/health`
2. Check config.yaml API URL
3. UI will show cached data when backend unavailable
