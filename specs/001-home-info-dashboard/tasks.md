# Tasks: Home Information Dashboard

**Input**: Design documents from `/specs/001-home-info-dashboard/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/` (Raspberry Pi 4)
- **UI**: `ui/src/`, `ui/tests/` (Raspberry Pi Zero W)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure for both backend and UI components

- [X] T001 Create project directory structure per implementation plan (backend/, ui/, specs/)
- [X] T002 [P] Initialize backend Python project with requirements.txt in backend/requirements.txt
- [X] T003 [P] Initialize UI Python project with requirements.txt in ui/requirements.txt
- [X] T004 [P] Create backend configuration module in backend/src/config.py
- [X] T005 [P] Create UI configuration module in ui/src/config.py
- [X] T006 [P] Setup backend pytest configuration in backend/tests/conftest.py
- [X] T007 [P] Setup UI pytest-qt configuration in ui/tests/conftest.py
- [X] T008 Create example configuration files (backend/config.example.yaml, ui/config.example.yaml)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**Backend Foundations:**

- [X] T009 Setup SQLite database connection and session management in backend/src/database.py
- [X] T010 Create base SQLAlchemy model class in backend/src/models/base.py
- [X] T011 [P] Create SystemSettings model in backend/src/models/settings.py
- [X] T012 Implement database initialization script in backend/src/models/init_db.py
- [X] T013 Create FastAPI application factory in backend/src/api/main.py
- [X] T014 [P] Implement health check endpoint in backend/src/api/routes/health.py
- [X] T015 [P] Implement settings CRUD endpoints in backend/src/api/routes/settings.py
- [X] T016 Setup error handling middleware in backend/src/api/middleware.py
- [X] T017 Create Pydantic schemas for API responses in backend/src/schemas/base.py

**UI Foundations:**

- [X] T018 Create PySide6 application entry point in ui/src/main.py
- [X] T019 Create base QWidget class for all views in ui/src/views/base_view.py
- [X] T020 Implement QStackedWidget screen manager in ui/src/controllers/navigation.py
- [X] T021 Create backend API client with error handling in ui/src/services/api_client.py
- [X] T022 Implement local data cache service in ui/src/services/data_cache.py
- [X] T023 [P] Create status indicator component in ui/src/components/status_indicator.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - View Current Time and Date (Priority: P1) - MVP

**Goal**: Display a full-screen clock (HH:MM format) with date that boots as the default view

**Independent Test**: Power on display and verify time/date visibility from 2-3 meters away

### Implementation for User Story 1

- [ ] T024 [US1] Create clock widget component with large HH:MM display in ui/src/components/clock_widget.py
- [ ] T025 [US1] Implement full-screen clock view in ui/src/views/clock_view.py
- [ ] T026 [US1] Add 1-second QTimer for clock updates in ui/src/views/clock_view.py
- [ ] T027 [US1] Configure application to boot into clock view in ui/src/main.py
- [ ] T028 [US1] Add fullscreen kiosk mode configuration in ui/src/main.py
- [ ] T029 [US1] Style clock for readability at 2-3 meters (large font, high contrast) in ui/src/views/clock_view.py

**Checkpoint**: Full-screen clock displays and updates every second - MVP deliverable

---

## Phase 4: User Story 2 - Navigate Between Information Screens (Priority: P1)

**Goal**: Touch-based navigation with fixed menu to switch between screens in under 100ms

**Independent Test**: Touch clock to transition to Weekly Calendar, then use navigation menu

### Implementation for User Story 2

- [ ] T030 [US2] Create navigation bar component in ui/src/components/nav_bar.py
- [ ] T031 [US2] Implement screen preloading in QStackedWidget in ui/src/controllers/navigation.py
- [ ] T032 [US2] Add touch event handler for clock-to-calendar transition in ui/src/views/clock_view.py
- [ ] T033 [US2] Implement inactivity timeout controller in ui/src/controllers/inactivity.py
- [ ] T034 [US2] Configure 2-minute default inactivity timeout in ui/src/config.py
- [ ] T035 [US2] Add return-to-clock on inactivity timeout in ui/src/controllers/inactivity.py
- [ ] T036 [US2] Integrate navigation bar into all views in ui/src/views/base_view.py
- [ ] T037 [US2] Ensure screen transitions complete under 100ms (preload optimization) in ui/src/controllers/navigation.py

**Checkpoint**: Can navigate between clock and placeholder screens via touch

---

## Phase 5: User Story 9 - Presence-Based Power Management (Priority: P2)

**Goal**: Automatic brightness adjustment based on PIR motion sensor presence detection

**Independent Test**: Enter/leave room and verify brightness adjusts appropriately

### Implementation for User Story 9

- [ ] T038 [US9] Implement PIR sensor service using gpiozero MotionSensor in ui/src/services/presence.py
- [ ] T039 [US9] Create brightness controller for rpi-backlight in ui/src/controllers/brightness.py
- [ ] T040 [US9] Add presence detection callbacks (presence_detected, presence_lost) in ui/src/services/presence.py
- [ ] T041 [US9] Implement 30-second timeout before ambient mode in ui/src/services/presence.py
- [ ] T042 [US9] Connect presence events to brightness controller in ui/src/main.py
- [ ] T043 [US9] Add night mode schedule support in ui/src/controllers/brightness.py
- [ ] T044 [US9] Configure brightness levels (ambient: 20, active: 180) in ui/src/config.py
- [ ] T045 [US9] Handle PIR sensor failure gracefully (default to active brightness) in ui/src/services/presence.py

**Checkpoint**: Screen dims when no presence, brightens when motion detected

---

## Phase 6: User Story 3 - View Today's Schedule and Environment (Priority: P2)

**Goal**: Display today's calendar events, active reminders, and room temperature

**Independent Test**: Navigate to Today View and verify events, reminders, and temperature display

### Backend Implementation for User Story 3

- [ ] T046 [P] [US3] Create Event model in backend/src/models/event.py
- [ ] T047 [P] [US3] Create Reminder model in backend/src/models/reminder.py
- [ ] T048 [P] [US3] Create TemperatureReading model in backend/src/models/temperature.py
- [ ] T049 [US3] Create Event Pydantic schemas in backend/src/schemas/event.py
- [ ] T050 [US3] Create Reminder Pydantic schemas in backend/src/schemas/reminder.py
- [ ] T051 [US3] Create Temperature Pydantic schemas in backend/src/schemas/temperature.py
- [ ] T052 [US3] Implement Google Calendar sync service in backend/src/services/calendar_sync.py
- [ ] T053 [US3] Implement OAuth2 flow for Google Calendar in backend/src/services/calendar_sync.py
- [ ] T054 [US3] Implement incremental sync with syncToken in backend/src/services/calendar_sync.py
- [ ] T055 [US3] Implement temperature sensor reading service in backend/src/services/temperature.py
- [ ] T056 [US3] Implement /api/today endpoint in backend/src/api/routes/today.py
- [ ] T057 [US3] Implement /api/temperature endpoint in backend/src/api/routes/temperature.py
- [ ] T058 [US3] Implement /api/reminders endpoints (GET, POST, dismiss) in backend/src/api/routes/reminders.py
- [ ] T059 [US3] Add background scheduler for calendar sync (5-10 min) in backend/src/services/scheduler.py
- [ ] T060 [US3] Add background scheduler for temperature reading (15-30 sec) in backend/src/services/scheduler.py

### UI Implementation for User Story 3

- [ ] T061 [US3] Implement Today View screen in ui/src/views/today_view.py
- [ ] T062 [US3] Create event list component in ui/src/components/event_list.py
- [ ] T063 [US3] Create reminder list component in ui/src/components/reminder_list.py
- [ ] T064 [US3] Create temperature display component in ui/src/components/temperature_display.py
- [ ] T065 [US3] Add periodic data refresh for Today View (event-driven updates) in ui/src/views/today_view.py
- [ ] T066 [US3] Implement configurable display density (compact: 3-4, standard: 5-6 items) in ui/src/views/today_view.py
- [ ] T067 [US3] Add stale data indicator (3x update interval threshold) in ui/src/views/today_view.py

**Checkpoint**: Today View shows calendar events, reminders, and room temperature

---

## Phase 7: User Story 4 - View Weekly Calendar Overview (Priority: P2)

**Goal**: Display 7-day calendar overview with event titles

**Independent Test**: Navigate to Week View and verify 7 days of events displayed without scrolling

### Backend Implementation for User Story 4

- [ ] T068 [US4] Implement /api/week endpoint in backend/src/api/routes/week.py
- [ ] T069 [US4] Create WeekResponse Pydantic schema in backend/src/schemas/week.py

### UI Implementation for User Story 4

- [ ] T070 [US4] Implement Week View screen in ui/src/views/week_view.py
- [ ] T071 [US4] Create 7-day calendar grid component in ui/src/components/week_grid.py
- [ ] T072 [US4] Display event titles (truncated for density) in ui/src/components/week_grid.py
- [ ] T073 [US4] Add today highlight indicator in ui/src/views/week_view.py
- [ ] T074 [US4] Ensure no scrolling required for default view in ui/src/views/week_view.py

**Checkpoint**: Week View displays 7-day overview with event titles

---

## Phase 8: User Story 5 - View Monthly Calendar (Priority: P3)

**Goal**: Display monthly calendar grid with event indicators (dots)

**Independent Test**: Navigate to Month View and verify calendar grid with event dots

### Backend Implementation for User Story 5

- [ ] T075 [US5] Implement /api/month endpoint in backend/src/api/routes/month.py
- [ ] T076 [US5] Create MonthResponse Pydantic schema in backend/src/schemas/month.py

### UI Implementation for User Story 5

- [ ] T077 [US5] Implement Month View screen in ui/src/views/month_view.py
- [ ] T078 [US5] Create monthly calendar grid component in ui/src/components/month_grid.py
- [ ] T079 [US5] Add event indicator dots for days with events in ui/src/components/month_grid.py
- [ ] T080 [US5] Add today highlight indicator in ui/src/views/month_view.py

**Checkpoint**: Month View displays calendar grid with event indicators

---

## Phase 9: User Story 6 - View Weather Information (Priority: P3)

**Goal**: Display current weather and 5-day forecast with condition icons

**Independent Test**: Navigate to Weather View and verify current conditions and forecast

### Backend Implementation for User Story 6

- [ ] T081 [P] [US6] Create WeatherData model in backend/src/models/weather.py
- [ ] T082 [US6] Create Weather Pydantic schemas in backend/src/schemas/weather.py
- [ ] T083 [US6] Implement Open-Meteo API integration service in backend/src/services/weather_sync.py
- [ ] T084 [US6] Add weather condition code mapping in backend/src/services/weather_sync.py
- [ ] T085 [US6] Implement /api/weather endpoint in backend/src/api/routes/weather.py
- [ ] T086 [US6] Add background scheduler for weather sync (30-60 min) in backend/src/services/scheduler.py

### UI Implementation for User Story 6

- [ ] T087 [US6] Implement Weather View screen in ui/src/views/weather_view.py
- [ ] T088 [US6] Create current weather display component in ui/src/components/current_weather.py
- [ ] T089 [US6] Create 5-day forecast component in ui/src/components/forecast_display.py
- [ ] T090 [US6] Add weather condition icons in ui/src/assets/weather_icons/
- [ ] T091 [US6] Display temperature in Celsius with condition text in ui/src/views/weather_view.py

**Checkpoint**: Weather View displays current conditions and 5-day forecast

---

## Phase 10: User Story 7 - View and Manage Notes/Memos (Priority: P3)

**Goal**: Display notes in sticky-note style layout, synced from backend

**Independent Test**: Navigate to Notes View and verify notes displayed in sticky-note layout

### Backend Implementation for User Story 7

- [ ] T092 [P] [US7] Create Note model in backend/src/models/note.py
- [ ] T093 [US7] Create Note Pydantic schemas in backend/src/schemas/note.py
- [ ] T094 [US7] Implement /api/notes endpoints (GET, POST, PUT, DELETE) in backend/src/api/routes/notes.py

### UI Implementation for User Story 7

- [ ] T095 [US7] Implement Notes View screen in ui/src/views/notes_view.py
- [ ] T096 [US7] Create sticky-note component in ui/src/components/sticky_note.py
- [ ] T097 [US7] Implement sticky-note grid layout in ui/src/views/notes_view.py
- [ ] T098 [US7] Add note color support (hex color codes) in ui/src/components/sticky_note.py
- [ ] T099 [US7] Add on-change refresh for notes data in ui/src/views/notes_view.py

**Checkpoint**: Notes View displays notes in sticky-note layout

---

## Phase 11: User Story 8 - Access Protected Information (Priority: P3)

**Goal**: PIN-protected views with no lockout policy

**Independent Test**: Attempt to access protected view and verify PIN entry required

### Backend Implementation for User Story 8

- [ ] T100 [P] [US8] Create ProtectedViewConfig model in backend/src/models/protected_view.py
- [ ] T101 [US8] Create PIN verification Pydantic schemas in backend/src/schemas/protected.py
- [ ] T102 [US8] Implement PIN hashing with bcrypt in backend/src/services/pin_service.py
- [ ] T103 [US8] Implement /api/protected/{viewName}/verify endpoint in backend/src/api/routes/protected.py

### UI Implementation for User Story 8

- [ ] T104 [US8] Create PIN entry dialog component in ui/src/components/pin_dialog.py
- [ ] T105 [US8] Implement protected view wrapper in ui/src/views/protected_view.py
- [ ] T106 [US8] Add PIN verification flow before showing protected content in ui/src/views/protected_view.py
- [ ] T107 [US8] Display error message on incorrect PIN (no lockout) in ui/src/components/pin_dialog.py
- [ ] T108 [US8] Add protected view navigation integration in ui/src/controllers/navigation.py

**Checkpoint**: Protected views require PIN entry, incorrect PIN shows error with retry

---

## Phase 12: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

### Reliability & Error Handling

- [ ] T109 Implement backend unavailable handling in UI (show cached data) in ui/src/services/api_client.py
- [ ] T110 Add backend status indicator visibility across all views in ui/src/components/status_indicator.py
- [ ] T111 Implement automatic recovery when backend reconnects in ui/src/services/api_client.py
- [ ] T112 Add staleness indicators for all data types (3x update interval) in ui/src/services/data_cache.py

### Performance & Stability

- [ ] T113 Ensure all network/IO operations run on QThreadPool in ui/src/services/api_client.py
- [ ] T114 Add memory optimization for long-running operation (2+ weeks) in ui/src/main.py
- [ ] T115 Implement graceful degradation on sensor failure in ui/src/services/presence.py
- [ ] T116 Add structured logging for debugging in backend/src/logging_config.py and ui/src/logging_config.py

### Deployment

- [ ] T117 [P] Create backend systemd service file in backend/deploy/homedashboard-backend.service
- [ ] T118 [P] Create UI systemd service file in ui/deploy/homedashboard-ui.service
- [ ] T119 [P] Create backend README with setup instructions in backend/README.md
- [ ] T120 [P] Create UI README with setup instructions in ui/README.md
- [ ] T121 Validate quickstart.md instructions end-to-end in specs/001-home-info-dashboard/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1: Setup
    ↓
Phase 2: Foundational (BLOCKS all user stories)
    ↓
┌───────────────────────────────────────────────────────────────┐
│ User Stories can proceed in parallel OR in priority order:    │
│                                                               │
│ Phase 3: US1 (Clock) ────────→ MVP Deliverable               │
│     ↓                                                         │
│ Phase 4: US2 (Navigation) ───→ Enables access to other views │
│     ↓                                                         │
│ Phase 5: US9 (Presence) ─────→ Power management               │
│     ↓                                                         │
│ Phase 6: US3 (Today) ────────→ Calendar/Reminders/Temp        │
│ Phase 7: US4 (Week) ─────────→ Weekly calendar                │
│     ↓                                                         │
│ Phase 8-11: US5-US8 (P3) ────→ Additional views               │
└───────────────────────────────────────────────────────────────┘
    ↓
Phase 12: Polish
```

### User Story Dependencies

| Story | Depends On | Can Run Parallel With |
|-------|------------|----------------------|
| US1 (Clock) | Foundational | None (MVP first) |
| US2 (Navigation) | US1 | None |
| US9 (Presence) | Foundational | US3, US4 |
| US3 (Today) | Foundational | US9, US4 |
| US4 (Week) | Foundational | US9, US3 |
| US5 (Month) | US3 (Event model) | US6, US7, US8 |
| US6 (Weather) | Foundational | US5, US7, US8 |
| US7 (Notes) | Foundational | US5, US6, US8 |
| US8 (Protected) | Foundational | US5, US6, US7 |

### Within Each User Story

1. Backend models first (parallelizable)
2. Backend schemas
3. Backend services
4. Backend endpoints
5. UI components (parallelizable)
6. UI view integration

---

## Parallel Execution Examples

### Setup Phase (T001-T008)

```bash
# Parallel group 1:
T002 Initialize backend Python project
T003 Initialize UI Python project

# Parallel group 2:
T004 Create backend config.py
T005 Create UI config.py

# Parallel group 3:
T006 Setup backend pytest
T007 Setup UI pytest-qt
```

### User Story 3 Backend Models (T046-T048)

```bash
# All three can run in parallel (different files):
T046 Create Event model in backend/src/models/event.py
T047 Create Reminder model in backend/src/models/reminder.py
T048 Create TemperatureReading model in backend/src/models/temperature.py
```

### User Story 6 & 7 Can Run in Parallel

```bash
# Developer A - Weather (US6):
T081-T091 All Weather tasks

# Developer B - Notes (US7):
T092-T099 All Notes tasks
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: US1 (Clock Display)
4. **STOP and VALIDATE**: Clock displays, updates every second
5. Complete Phase 4: US2 (Navigation)
6. **STOP and VALIDATE**: Can navigate via touch, inactivity timeout works
7. Deploy as working wall clock with navigation skeleton

### Core Features (Add US9, US3, US4)

1. Phase 5: US9 (Presence) - Brightness management
2. Phase 6: US3 (Today) - Calendar, reminders, temperature
3. Phase 7: US4 (Week) - Weekly calendar
4. **VALIDATE**: Core dashboard functionality complete

### Extended Features (Add US5-US8)

1. Phase 8: US5 (Month) - Monthly calendar
2. Phase 9: US6 (Weather) - Weather display
3. Phase 10: US7 (Notes) - Sticky notes
4. Phase 11: US8 (Protected) - PIN protection
5. Phase 12: Polish - Cross-cutting improvements

---

## Summary

| Phase | User Story | Tasks | Parallel Opportunities |
|-------|------------|-------|----------------------|
| 1 | Setup | T001-T008 | 6 |
| 2 | Foundational | T009-T023 | 5 |
| 3 | US1 - Clock (P1) | T024-T029 | 0 |
| 4 | US2 - Navigation (P1) | T030-T037 | 0 |
| 5 | US9 - Presence (P2) | T038-T045 | 0 |
| 6 | US3 - Today (P2) | T046-T067 | 5 |
| 7 | US4 - Week (P2) | T068-T074 | 0 |
| 8 | US5 - Month (P3) | T075-T080 | 0 |
| 9 | US6 - Weather (P3) | T081-T091 | 1 |
| 10 | US7 - Notes (P3) | T092-T099 | 1 |
| 11 | US8 - Protected (P3) | T100-T108 | 1 |
| 12 | Polish | T109-T121 | 4 |

**Total Tasks**: 121
**Parallel Opportunities**: 23 tasks marked [P]
**MVP Scope**: Phases 1-4 (US1 + US2) = 37 tasks

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Backend and UI can be developed in parallel by different team members
- Each user story phase results in an independently testable increment
- Commit after each task or logical group
- Validate quickstart.md instructions after completing Polish phase
