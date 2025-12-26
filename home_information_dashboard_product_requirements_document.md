# Product Requirements Document (PRD)

## Product Name
Home Information Dashboard (HID)

## Version
v1.0 (Initial)

## Author
Shehan

## Status
Draft – Ready for implementation

---

## 1. Purpose
The Home Information Dashboard (HID) is a dedicated, always-on living-area display designed to show calendar information, reminders, memos, and environmental data in a smooth, stable, appliance-like UI. The system prioritizes reliability, visual smoothness, and long-term maintainability.

The dashboard is **not** intended to behave like a tablet or general-purpose computer. It is a fixed-function information display.

---

## 2. Goals & Non-Goals

### Goals
- Always-on display (24/7)
- Smooth, jitter-free UI
- Clear separation between UI and backend services
- Simple navigation between information screens
- Easy backend updates without interrupting UI
- Upgradeable hardware path without UI redesign

### Non-Goals
- No full web browsing
- No heavy animations or transitions
- No user authentication on the display itself
- No multitasking or windowed UI

---

## 3. Target Hardware

### Display Device (UI Node)
- Raspberry Pi Zero W (initial)
- Planned upgrade: Raspberry Pi Zero 2 W
- 7-inch or 10-inch touchscreen display

### Backend Device (Service Node)
- Raspberry Pi 4
- Runs all backend services and data storage

---

## 4. System Architecture

### High-Level Architecture
- UI and backend run on separate devices
- UI communicates with backend over local network
- Backend updates must not interrupt UI rendering

```
[ Phone / Laptop ]
        |
        v
[ Raspberry Pi 4 ]  <-- Backend Services
        |
        v
[ Raspberry Pi Zero W ] <-- UI Display
```

---

## 5. Software Stack

### UI Device
- OS: Raspberry Pi OS Lite
- UI Framework: Python + PySide6 (Qt)
- Window Mode: Fullscreen (kiosk-style)
- Display server: Xorg

### Backend Device
- OS: Raspberry Pi OS
- Backend Framework: FastAPI (Python)
- Database: SQLite
- Scheduling: systemd timers / background workers

---

## 6. UI Design Principles (Critical)

- The clock is the primary anchor of the UI and must always be visible
- The UI behaves as a calm, ambient appliance, not a tablet or web app
- Fixed layouts only (no dynamic resizing)
- Minimal animations
- Preloaded screens (no recreation on navigation)
- Event-driven updates only
- GPU-friendly rendering
- Consistent typography and spacing

The UI must feel patient and predictable. Content must never change automatically based on motion alone.

---

## 7. Screen Navigation Model

### 7.1 Navigation Philosophy

- Screen transitions occur **only** on explicit user interaction (touch)
- Motion or presence detection must **never** trigger navigation changes
- The system must not assume user intent based on proximity or movement

### 7.2 Navigation Structure

- Fixed top or side navigation bar
- Screen switching implemented using QStackedWidget
- Default informational screen: Weekly Calendar

### 7.3 Supported Screens

1. Full-Screen Clock (Ambient / Default)
2. Weekly Calendar (Default interactive view)
3. Today View
4. Month View
5. Weather View
6. Notes / Memos View
7. Protected Views (PIN required, e.g. Monthly Budget)

---

## 8. Screen Definitions

### 8.0 Full-Screen Clock (Primary & Ambient Mode)

The clock is the core element of the dashboard and defines the system state.

Behavior:
- Always visible in all modes
- Expands to full-screen in Ambient / No-Presence mode
- Displays large time (HH:MM)
- Optional date display
- Very low brightness in Ambient Mode
- Minimal refresh and no animations

Transition rules:
- System boots into Full-Screen Clock
- Ambient Mode always displays the Full-Screen Clock
- The system remains in Clock mode until explicit touch interaction
- Touching the clock transitions to the Weekly Calendar view

The clock must never be hidden, replaced, or dismissed.

---

### 8.1 Today View (Default)
- Large clock and date
- Today’s calendar events
- Active reminders
- Room temperature

### 8.2 Week View
- 7-day calendar overview
- Event titles only
- No scrolling by default

### 8.3 Month View
- Monthly calendar grid
- Event indicators (dots)

### 8.4 Weather View
- Current weather
- 5-day forecast
- Temperature and condition icons

### 8.5 Notes / Memos View
- List of short notes
- Sticky-note style layout

---

## 9. Data Update Strategy

| Data Type | Update Frequency |
|---------|-----------------|
| Clock | Every 1 second |
| Room temperature | Every 15–30 seconds |
| Calendar | Every 5–10 minutes |
| Weather | Every 30–60 minutes |
| Notes | On change only |

UI updates must only occur when data changes.

---

## 10. Backend API (Initial)

### Example Endpoints
```
GET /api/today
GET /api/week
GET /api/month
GET /api/weather
GET /api/temperature
GET /api/notes
```

Responses are JSON only.

---

## 11. Performance Requirements

- UI must remain responsive under all conditions
- No blocking operations on UI thread
- All IO and network operations handled in worker threads
- Screen transitions < 100 ms

---

## 12. Reliability & Failure Handling

- UI must continue running if backend is temporarily unavailable
- Last known data should be cached
- Display clear "Data unavailable" indicators
- Automatic recovery when backend reconnects

---

## 13. Boot & Runtime Behavior

### UI Device
- Boot directly into fullscreen dashboard
- No login screen
- Screen never sleeps

### Backend Device
- Services start automatically on boot
- Can be updated or restarted independently

---

## 14. Power Management, Presence & Intent Handling

### 14.1 Separation of Concerns

Presence detection and user intent are treated as separate concepts.

- Presence detection (motion) is used **only** for power and brightness control
- User intent is determined **only** via explicit touch interaction

Motion detection must never cause screen navigation or content changes.

---

### 14.2 Presence Detection (Power Management)

- Implemented using PIR or equivalent sensor
- Used to control:
  - Screen brightness
  - Ambient vs Active display mode

Presence states:

1. No Presence
   - Ambient Mode active
   - Full-Screen Clock displayed
   - Very low brightness

2. Presence Detected
   - Screen brightness increases
   - Remains in Full-Screen Clock
   - No automatic navigation

---

### 14.3 Intent Detection (Interaction)

Intent is detected only via:
- Touch interaction on the display

On intent detection:
- Transition from Full-Screen Clock to Weekly Calendar
- Enable menu navigation

---

### 14.4 Inactivity Handling

- After a configurable period of no interaction:
  - Return to Full-Screen Clock
  - Enter Ambient Mode if no presence is detected

---

### 14.5 Night Mode (Optional)

- Scheduled or presence-based
- Extremely dim Full-Screen Clock
- Minimal updates

---

## 15. Upgrade Strategy

- UI code must run unchanged on Raspberry Pi Zero W and Zero 2 W
- Hardware upgrade must not require UI redesign
- Future features added primarily on backend

---

## 15. MVP Scope (Phase 1)

Included:
- Today View
- Clock and date
- Reminders
- Room temperature
- Navigation menu

Excluded:
- Email integration
- Advanced animations
- User profiles

---

## 16. Success Criteria

- UI runs continuously for weeks without restart
- No visible jitter during normal use
- Backend updates do not affect display stability
- Clear, readable information from 2–3 meters away

---

## 17. Future Considerations (Out of Scope)

- Voice input
- Home automation control
- Multi-room displays
- Cloud access

---

## 18. Final Notes

This product prioritizes **stability, smoothness, and longevity** over feature density. All design and implementation decisions must align with this principle.

