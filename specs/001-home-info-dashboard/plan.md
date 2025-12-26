# Implementation Plan: Home Information Dashboard

**Branch**: `001-home-info-dashboard` | **Date**: 2025-12-25 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-home-info-dashboard/spec.md`

## Summary

Build a dedicated, always-on living-area display system with two components: a UI display device (Raspberry Pi Zero W) showing calendar, reminders, memos, weather, and environmental data with an always-visible clock, and a backend service device (Raspberry Pi 4) providing data aggregation from Google Calendar, weather APIs, and sensors. The system prioritizes stability, smooth rendering, and appliance-like reliability over feature density.

## Technical Context

**Language/Version**: Python 3.11 (both UI and backend)
**Primary Dependencies**:
- UI: PySide6 (Qt6 for Python), requests
- Backend: FastAPI, SQLite, google-api-python-client, httpx
**Storage**: SQLite (backend), local cache files (UI)
**Testing**: pytest with pytest-qt (UI), pytest with httpx test client (backend)
**Target Platform**:
- UI: Raspberry Pi Zero W / Zero 2 W, Raspberry Pi OS Lite, Xorg, 7-10" touchscreen
- Backend: Raspberry Pi 4, Raspberry Pi OS
**Project Type**: Distributed system (UI device + Backend device)
**Performance Goals**:
- Screen transitions < 100ms
- Touch response < 200ms
- Clock update every 1 second
- UI thread never blocked
**Constraints**:
- Limited CPU/RAM on Pi Zero W
- Always-on 24/7 operation
- No visible jitter or flicker
- Must run 2+ weeks without restart
**Scale/Scope**: Single household, 7 screens, ~150-300 API calls/day to Google Calendar

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The project constitution contains placeholder content without specific principles defined. Proceeding with standard software engineering best practices:

| Gate | Status | Notes |
|------|--------|-------|
| Clear separation of concerns | PASS | UI and Backend are separate deployable units |
| Testability | PASS | Each component independently testable |
| Simplicity | PASS | Minimal dependencies, focused functionality |
| Maintainability | PASS | Standard Python patterns, clear module structure |

## Project Structure

### Documentation (this feature)

```text
specs/001-home-info-dashboard/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (API schemas)
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/          # SQLAlchemy/Pydantic models
│   │   ├── event.py
│   │   ├── reminder.py
│   │   ├── note.py
│   │   ├── weather.py
│   │   └── settings.py
│   ├── services/        # Business logic
│   │   ├── calendar_sync.py    # Google Calendar integration
│   │   ├── weather_sync.py     # Weather API integration
│   │   ├── temperature.py      # Sensor reading service
│   │   └── cache.py            # Data caching logic
│   ├── api/             # FastAPI routes
│   │   ├── routes/
│   │   │   ├── today.py
│   │   │   ├── week.py
│   │   │   ├── month.py
│   │   │   ├── weather.py
│   │   │   ├── notes.py
│   │   │   ├── temperature.py
│   │   │   └── health.py
│   │   └── main.py
│   └── config.py        # Configuration management
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── requirements.txt
└── README.md

ui/
├── src/
│   ├── views/           # Qt screens (QWidget subclasses)
│   │   ├── clock_view.py       # Full-screen clock (P1)
│   │   ├── today_view.py       # Today's schedule (P2)
│   │   ├── week_view.py        # Weekly calendar (P2)
│   │   ├── month_view.py       # Monthly calendar (P3)
│   │   ├── weather_view.py     # Weather display (P3)
│   │   ├── notes_view.py       # Notes/memos (P3)
│   │   └── protected_view.py   # PIN-protected views (P3)
│   ├── components/      # Reusable UI components
│   │   ├── clock_widget.py     # Always-visible clock
│   │   ├── nav_bar.py          # Navigation bar
│   │   ├── status_indicator.py # Backend status indicator
│   │   └── pin_dialog.py       # PIN entry dialog
│   ├── services/        # Data fetching & caching
│   │   ├── api_client.py       # Backend API client
│   │   ├── data_cache.py       # Local data caching
│   │   └── presence.py         # PIR sensor integration
│   ├── controllers/     # Screen management
│   │   ├── navigation.py       # Screen switching logic
│   │   ├── brightness.py       # Brightness control
│   │   └── inactivity.py       # Inactivity timeout handler
│   ├── main.py          # Application entry point
│   └── config.py        # UI configuration
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── requirements.txt
└── README.md
```

**Structure Decision**: Distributed system with separate `backend/` and `ui/` directories at repository root. Each component is independently deployable, testable, and maintainable. This reflects the physical separation of the Raspberry Pi 4 (backend) and Raspberry Pi Zero W (UI) devices.

## Complexity Tracking

No constitution violations requiring justification. The two-device architecture is explicitly required by the PRD to enable independent updates and match the hardware constraints (Pi Zero W cannot run backend services efficiently).
