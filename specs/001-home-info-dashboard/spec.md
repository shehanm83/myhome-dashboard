# Feature Specification: Home Information Dashboard

**Feature Branch**: `001-home-info-dashboard`
**Created**: 2025-12-25
**Status**: Draft
**Input**: User description: "Home Information Dashboard (HID) - A dedicated, always-on living-area display designed to show calendar information, reminders, memos, and environmental data in a smooth, stable, appliance-like UI."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View Current Time and Date (Priority: P1)

A household member glances at the dashboard from across the room to check the current time and date. The clock is always visible regardless of what screen is active, functioning as the primary anchor of the display.

**Why this priority**: The clock is explicitly defined as the core element of the dashboard. The system boots into Full-Screen Clock mode and the clock must never be hidden, replaced, or dismissed. This is the foundational functionality.

**Independent Test**: Can be fully tested by powering on the display and verifying time/date visibility from 2-3 meters away, delivering immediate value as a reliable wall clock.

**Acceptance Scenarios**:

1. **Given** the dashboard is powered on, **When** the system boots, **Then** the Full-Screen Clock is displayed with large HH:MM format and date
2. **Given** any screen is active, **When** I look at the dashboard, **Then** the current time is always visible
3. **Given** the Full-Screen Clock is displayed, **When** no one is present (detected by motion sensor), **Then** the display enters Ambient Mode with very low brightness

---

### User Story 2 - Navigate Between Information Screens (Priority: P1)

A household member touches the display to access different information views (calendar, weather, notes) and navigates using a fixed menu.

**Why this priority**: Touch-based navigation is the only method for user intent detection. This is essential for accessing any information beyond the clock.

**Independent Test**: Can be tested by touching the clock to transition to Weekly Calendar, then using navigation menu to access other screens.

**Acceptance Scenarios**:

1. **Given** the Full-Screen Clock is displayed, **When** I touch the screen, **Then** the display transitions to the Weekly Calendar view
2. **Given** any screen is active, **When** I select a different screen from the navigation menu, **Then** the display transitions to that screen in under 100ms
3. **Given** I am viewing any information screen, **When** no touch interaction occurs for a configurable period, **Then** the display returns to the Full-Screen Clock

---

### User Story 3 - View Today's Schedule and Environment (Priority: P2)

A household member checks today's calendar events, active reminders, and current room temperature at a glance on the Today View screen.

**Why this priority**: The Today View is the primary interactive view combining multiple data types (calendar, reminders, temperature) for daily planning. It's included in the MVP scope.

**Independent Test**: Can be tested by navigating to Today View and verifying calendar events, reminders, and temperature are displayed clearly.

**Acceptance Scenarios**:

1. **Given** I am on the Today View, **When** I look at the screen, **Then** I see today's calendar events, active reminders, and current room temperature
2. **Given** new calendar data is available from the backend, **When** the update interval (5-10 minutes) elapses, **Then** the display updates without flickering or jitter
3. **Given** the room temperature changes, **When** the update interval (15-30 seconds) elapses, **Then** the new temperature is displayed

---

### User Story 4 - View Weekly Calendar Overview (Priority: P2)

A household member views a 7-day calendar overview showing event titles to plan their week ahead.

**Why this priority**: Weekly planning is a core calendar use case and the default interactive view after touching the clock.

**Independent Test**: Can be tested by navigating to Week View and verifying 7 days of events are displayed without scrolling.

**Acceptance Scenarios**:

1. **Given** I am on the Week View, **When** I look at the screen, **Then** I see a 7-day overview with event titles
2. **Given** the Week View is displayed, **When** calendar data updates, **Then** the view refreshes without requiring scrolling for the default view

---

### User Story 5 - View Monthly Calendar (Priority: P3)

A household member views a monthly calendar grid with event indicators to see scheduling patterns for the month.

**Why this priority**: Monthly view provides broader planning perspective but is less frequently needed than daily/weekly views.

**Independent Test**: Can be tested by navigating to Month View and verifying the calendar grid displays event indicators (dots).

**Acceptance Scenarios**:

1. **Given** I am on the Month View, **When** I look at the screen, **Then** I see a monthly calendar grid with event indicators (dots)
2. **Given** events exist on multiple days, **When** viewing the Month View, **Then** each day with events shows an indicator

---

### User Story 6 - View Weather Information (Priority: P3)

A household member checks current weather conditions and the 5-day forecast.

**Why this priority**: Weather is important contextual information but secondary to calendar and time display.

**Independent Test**: Can be tested by navigating to Weather View and verifying current conditions and forecast are displayed.

**Acceptance Scenarios**:

1. **Given** I am on the Weather View, **When** I look at the screen, **Then** I see current weather conditions, temperature, and 5-day forecast with icons
2. **Given** weather data updates (every 30-60 minutes), **When** new data is available, **Then** the display updates smoothly

---

### User Story 7 - View and Manage Notes/Memos (Priority: P3)

A household member views short notes and memos displayed in a sticky-note style layout.

**Why this priority**: Notes provide household communication but are supplementary to time and calendar functions.

**Independent Test**: Can be tested by navigating to Notes View and verifying notes are displayed in sticky-note layout.

**Acceptance Scenarios**:

1. **Given** I am on the Notes View, **When** notes exist in the system, **Then** I see them displayed in a sticky-note style layout
2. **Given** a note is added via another device (phone/laptop), **When** the change is synced, **Then** the Notes View updates on next refresh

---

### User Story 8 - Access Protected Information (Priority: P3)

A household member accesses PIN-protected views (e.g., Monthly Budget) for sensitive information.

**Why this priority**: Privacy for sensitive data is important but limited to specific views only.

**Independent Test**: Can be tested by attempting to access a protected view and verifying PIN entry is required.

**Acceptance Scenarios**:

1. **Given** I select a protected view from the menu, **When** the view loads, **Then** I am prompted to enter a PIN
2. **Given** I enter the correct PIN, **When** I submit it, **Then** the protected content is displayed
3. **Given** I enter an incorrect PIN, **When** I submit it, **Then** I see an error message and can retry immediately (no lockout)

---

### User Story 9 - Presence-Based Power Management (Priority: P2)

The system automatically adjusts screen brightness based on presence detection to save power while remaining usable.

**Why this priority**: Power management extends hardware longevity and provides appropriate ambient lighting, critical for an always-on display.

**Independent Test**: Can be tested by entering/leaving the room and verifying brightness adjusts appropriately.

**Acceptance Scenarios**:

1. **Given** no presence is detected, **When** the timeout elapses, **Then** the display enters Ambient Mode with very low brightness showing Full-Screen Clock
2. **Given** presence is detected, **When** someone enters the room, **Then** the screen brightness increases but navigation does NOT change
3. **Given** Night Mode is enabled and the schedule triggers, **When** the display is in Ambient Mode, **Then** the clock displays at extremely dim brightness

---

### Edge Cases

- What happens when the backend is temporarily unavailable? The UI continues running, displays last known cached data, and shows "Data unavailable" indicators for stale data. Automatic recovery occurs when backend reconnects.
- What happens when a screen transition is triggered during a data update? Screen transitions complete first (under 100ms), then data updates are applied without blocking.
- What happens when presence detection sensor fails? The system defaults to active brightness mode to ensure visibility, logging the sensor error.
- What happens when inactivity timeout triggers while user is reading content? The configurable timeout should be long enough for reading. Users can touch the screen to reset the timer.
- What happens on power loss and restoration? The system boots directly into Full-Screen Clock without requiring login or manual intervention.

## Requirements *(mandatory)*

### Functional Requirements

#### Display & UI

- **FR-001**: System MUST display a Full-Screen Clock (HH:MM format) with optional date as the default view on boot
- **FR-002**: System MUST keep the clock visible at all times across all screens
- **FR-003**: System MUST use fixed layouts with no dynamic resizing
- **FR-004**: System MUST complete screen transitions in under 100 milliseconds
- **FR-005**: System MUST preload screens to prevent recreation during navigation
- **FR-006**: System MUST operate in fullscreen kiosk-style mode without login screens

#### Navigation

- **FR-007**: System MUST provide a fixed navigation bar (top or side positioned)
- **FR-008**: System MUST trigger screen transitions ONLY on explicit touch interaction, never on motion detection
- **FR-009**: System MUST support navigation to: Full-Screen Clock, Weekly Calendar, Today View, Month View, Weather View, Notes View, and Protected Views
- **FR-010**: System MUST return to Full-Screen Clock after a configurable period of no touch interaction (default: 2 minutes)

#### Data Display

- **FR-011**: System MUST display today's calendar events, active reminders, and room temperature on the Today View
- **FR-011a**: System MUST support configurable display density: compact mode (3-4 items per view) or standard mode (5-6 items per view)
- **FR-012**: System MUST display a 7-day calendar overview with event titles on the Week View (no scrolling required for default view)
- **FR-013**: System MUST display a monthly calendar grid with event indicators (dots) on the Month View
- **FR-014**: System MUST display current weather, 5-day forecast, temperature, and condition icons on the Weather View
- **FR-015**: System MUST display notes in a sticky-note style layout on the Notes View
- **FR-016**: System MUST require PIN entry before displaying protected views

#### Data Updates

- **FR-017**: System MUST update the clock display every 1 second
- **FR-018**: System MUST update room temperature every 15-30 seconds
- **FR-019**: System MUST update calendar data every 5-10 minutes
- **FR-020**: System MUST update weather data every 30-60 minutes
- **FR-021**: System MUST update notes only when changes occur
- **FR-022**: System MUST perform UI updates only when underlying data actually changes (event-driven)
- **FR-023**: System MUST perform all network and IO operations on background threads, never blocking the UI

#### Presence & Power Management

- **FR-024**: System MUST detect presence using motion sensor (PIR or equivalent)
- **FR-025**: System MUST use presence detection ONLY for brightness and power management, never for navigation changes
- **FR-026**: System MUST enter Ambient Mode (very low brightness, Full-Screen Clock) when no presence is detected
- **FR-027**: System MUST increase screen brightness when presence is detected
- **FR-028**: System MUST support an optional Night Mode with extremely dim clock display on a schedule

#### Reliability & Failure Handling

- **FR-029**: System MUST continue running the UI when the backend is temporarily unavailable
- **FR-030**: System MUST cache last known data for display during backend outages
- **FR-031**: System MUST display clear "Data unavailable" indicators when data age exceeds 3x the normal update interval (e.g., calendar stale after 15-30 minutes)
- **FR-031a**: System MUST display a persistent backend service status indicator when the backend is unreachable
- **FR-032**: System MUST automatically recover and refresh data when the backend reconnects
- **FR-033**: System MUST boot directly into the dashboard without requiring login or manual intervention

#### Configuration & Administration

- **FR-034**: System MUST support data entry for calendar, notes, and reminders via external devices (phone/laptop)
- **FR-035**: System MUST allow backend updates without interrupting UI display stability

### Key Entities

- **Event**: A calendar entry with title, date/time, and optional recurrence. Displayed on Today, Week, and Month views.
- **Reminder**: An active notification item with message and due date/time. Displayed on Today View.
- **Note/Memo**: A short text message for household communication. Displayed in Notes View.
- **Temperature Reading**: Current room temperature value with timestamp. Displayed on Today View.
- **Weather Data**: Current conditions and 5-day forecast including temperature and condition type. Displayed on Weather View.
- **Protected View Configuration**: View identifier and associated PIN for access control.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Display runs continuously for at least 2 weeks without requiring restart or manual intervention
- **SC-002**: No visible jitter, flicker, or animation stutter during normal operation
- **SC-003**: Screen transitions complete in under 100 milliseconds as perceived by the user
- **SC-004**: Information is clearly readable from 2-3 meters away
- **SC-005**: Backend service updates or restarts do not cause UI interruption or visual artifacts
- **SC-006**: UI remains responsive to touch input at all times, with touch response under 200 milliseconds
- **SC-007**: System recovers from temporary backend outage within 30 seconds of backend availability restoration
- **SC-008**: Clock accuracy remains within 1 second of actual time during normal operation
- **SC-009**: Brightness transitions between Ambient and Active modes occur smoothly without jarring changes
- **SC-010**: System boots to Full-Screen Clock within 60 seconds of power application

## Clarifications

### Session 2025-12-25

- Q: Which calendar service should the system support? → A: Google Calendar only (free tier, sufficient for household use)
- Q: What should the default inactivity timeout be before returning to Full-Screen Clock? → A: 2 minutes
- Q: When should data be considered stale and how should backend issues be indicated? → A: Data stale after 3x update interval; display a visible indicator when backend services are unreachable
- Q: What should happen after incorrect PIN attempts on protected views? → A: No lockout; unlimited retries with error message displayed
- Q: How many events/items should be displayed per view? → A: Configurable between compact (3-4 items) and standard (5-6 items) display modes

## Assumptions

- The Raspberry Pi Zero W (and later Zero 2 W) has sufficient processing power for the Qt-based UI with proper optimization
- Local network connectivity between UI and backend devices is reliable within the home environment
- Motion sensor (PIR) provides reliable presence detection for the room size and layout
- Calendar data is sourced from Google Calendar via its free API tier
- Weather data will be obtained from a weather API service by the backend
- Temperature sensor integration for room temperature will be handled by the backend
- Touch input on the 7-inch or 10-inch display will be responsive and accurate
- The household has a stable power supply for always-on operation

## Dependencies

- Backend service availability for data fetching (calendar, weather, temperature, notes)
- Network connectivity between UI device and backend device
- Google Calendar API access for event data
- External weather API for weather data
- Temperature sensor hardware for room temperature readings
- PIR motion sensor for presence detection
