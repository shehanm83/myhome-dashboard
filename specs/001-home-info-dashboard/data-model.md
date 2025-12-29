# Data Model: Home Information Dashboard

**Feature Branch**: `001-home-info-dashboard`
**Date**: 2025-12-26
**Related Spec**: [spec.md](./spec.md)

---

## Entity Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           Backend (Pi 4)                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────────────┐  │
│  │    Event     │    │   Reminder   │    │         Note             │  │
│  ├──────────────┤    ├──────────────┤    ├──────────────────────────┤  │
│  │ id           │    │ id           │    │ id                       │  │
│  │ title        │    │ message      │    │ content                  │  │
│  │ description  │    │ due_at       │    │ color                    │  │
│  │ start_time   │    │ is_active    │    │ position                 │  │
│  │ end_time     │    │ created_at   │    │ created_at               │  │
│  │ all_day      │    │ updated_at   │    │ updated_at               │  │
│  │ location     │    └──────────────┘    └──────────────────────────┘  │
│  │ created_at   │                                                       │
│  │ updated_at   │                                                       │
│  └──────────────┘                                                       │
│                                                                         │
│  ┌──────────────────────────┐    ┌─────────────────────────────────┐   │
│  │    TemperatureReading    │    │         WeatherData             │   │
│  ├──────────────────────────┤    ├─────────────────────────────────┤   │
│  │ id                       │    │ id                              │   │
│  │ value_celsius            │    │ location_lat                    │   │
│  │ recorded_at              │    │ location_lon                    │   │
│  │ sensor_id                │    │ current_temp                    │   │
│  └──────────────────────────┘    │ current_condition               │   │
│                                  │ forecast_json                   │   │
│  ┌──────────────────────────┐    │ fetched_at                      │   │
│  │   ProtectedViewConfig    │    └─────────────────────────────────┘   │
│  ├──────────────────────────┤                                          │
│  │ id                       │    ┌─────────────────────────────────┐   │
│  │ view_name                │    │         SystemSettings          │   │
│  │ pin_hash                 │    ├─────────────────────────────────┤   │
│  │ created_at               │    │ key                             │   │
│  │ updated_at               │    │ value                           │   │
│  └──────────────────────────┘    │ updated_at                      │   │
│                                  └─────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Entity Definitions

### Event

Calendar event stored locally in the system.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK | Internal unique identifier |
| title | String(500) | Not Null | Event title/summary |
| description | Text | Nullable | Event description |
| start_time | DateTime | Not Null | Event start (UTC) |
| end_time | DateTime | Not Null | Event end (UTC) |
| all_day | Boolean | Default: false | Whether all-day event |
| location | String(500) | Nullable | Event location |
| created_at | DateTime | Not Null | Creation timestamp |
| updated_at | DateTime | Not Null | Last update timestamp |

**Validation Rules:**
- `end_time` must be >= `start_time`
- `title` must not be empty

**State Transitions:** N/A (full CRUD operations supported)

---

### Reminder

User-created reminder with due date/time.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK | Internal unique identifier |
| message | String(500) | Not Null | Reminder text |
| due_at | DateTime | Not Null | Due date/time (UTC) |
| is_active | Boolean | Default: true | Whether reminder is active |
| created_at | DateTime | Not Null | Creation timestamp |
| updated_at | DateTime | Not Null | Last update timestamp |

**Validation Rules:**
- `message` must not be empty
- `due_at` must be in the future when creating

**State Transitions:**
```
active (is_active=true) → dismissed (is_active=false)
```

---

### Note

Short text memo for household communication.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK | Internal unique identifier |
| content | String(1000) | Not Null | Note text content |
| color | String(7) | Default: "#FFEB3B" | Hex color code |
| position | Integer | Default: 0 | Display order (0 = newest) |
| created_at | DateTime | Not Null | Creation timestamp |
| updated_at | DateTime | Not Null | Last update timestamp |

**Validation Rules:**
- `content` must not be empty
- `color` must be valid hex format (#RRGGBB)
- `position` must be >= 0

**State Transitions:** N/A (CRUD operations only)

---

### TemperatureReading

Room temperature sensor reading.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK | Internal unique identifier |
| value_celsius | Decimal(5,2) | Not Null | Temperature in Celsius |
| recorded_at | DateTime | Not Null | Measurement timestamp |
| sensor_id | String(50) | Default: "room1" | Sensor identifier |

**Validation Rules:**
- `value_celsius` must be between -50 and 100

**State Transitions:** N/A (append-only sensor data)

**Data Retention:** Keep last 24 hours of readings, aggregate older data.

---

### WeatherData

Current weather and forecast data from Open-Meteo API.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK | Internal unique identifier |
| location_lat | Decimal(9,6) | Not Null | Latitude |
| location_lon | Decimal(9,6) | Not Null | Longitude |
| current_temp | Decimal(5,2) | | Current temperature (C) |
| current_condition | String(50) | | Weather condition code |
| forecast_json | JSON | | 5-day forecast data |
| fetched_at | DateTime | Not Null | API fetch timestamp |

**Validation Rules:**
- `location_lat` must be between -90 and 90
- `location_lon` must be between -180 and 180

**forecast_json Structure:**
```json
{
  "daily": [
    {
      "date": "2025-12-25",
      "temp_max": 15.5,
      "temp_min": 8.2,
      "condition": "partly_cloudy"
    }
  ]
}
```

**State Transitions:** N/A (replaced on each API fetch)

---

### ProtectedViewConfig

PIN protection configuration for sensitive views.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK | Internal unique identifier |
| view_name | String(50) | Unique, Not Null | View identifier |
| pin_hash | String(128) | Not Null | Hashed PIN (bcrypt) |
| created_at | DateTime | Not Null | Creation timestamp |
| updated_at | DateTime | Not Null | Last update timestamp |

**Validation Rules:**
- `view_name` must be one of: "budget", "private_notes"
- PIN must be 4-6 digits before hashing

**Security Notes:**
- PIN stored as bcrypt hash, never plaintext
- No lockout policy (unlimited retries per spec clarification)

---

### SystemSettings

Key-value store for configurable settings.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| key | String(50) | PK | Setting key |
| value | String(500) | Not Null | Setting value |
| updated_at | DateTime | Not Null | Last update timestamp |

**Known Settings:**
| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `inactivity_timeout_seconds` | Integer | 120 | Return to clock timeout |
| `display_density` | String | "standard" | "compact" or "standard" |
| `brightness_ambient` | Integer | 20 | Ambient mode brightness (0-255) |
| `brightness_active` | Integer | 180 | Active mode brightness (0-255) |
| `location_lat` | Decimal | | Weather location latitude |
| `location_lon` | Decimal | | Weather location longitude |
| `night_mode_start` | String | "22:00" | Night mode start time |
| `night_mode_end` | String | "07:00" | Night mode end time |

---

## Relationships

```
Event ─────────────────────── standalone

Reminder ─────────────────── standalone

Note ─────────────────────── standalone

TemperatureReading ────────── belongs to Sensor (via sensor_id)

WeatherData ───────────────── standalone (single row per location)

ProtectedViewConfig ───────── standalone
```

---

## Data Volume Estimates

| Entity | Expected Volume | Growth Rate |
|--------|-----------------|-------------|
| Event | 50-200 active | Sync replaces |
| Reminder | 10-50 active | User-driven |
| Note | 10-30 active | User-driven |
| TemperatureReading | 5,760/day | 15-sec interval |
| WeatherData | 1 row | Replaced per fetch |
| SystemSettings | ~15 rows | Stable |

---

## Caching Strategy (UI Device)

The UI device caches data locally to survive backend outages.

| Data Type | Cache Duration | Staleness Threshold |
|-----------|----------------|---------------------|
| Events | 30 minutes | 15-30 min (3x interval) |
| Reminders | 30 minutes | 15-30 min |
| Notes | On change | 15-30 min |
| Temperature | 90 seconds | 45-90 sec (3x interval) |
| Weather | 2 hours | 90-180 min (3x interval) |

**Cache Format:** JSON files in `/var/cache/homedashboard/`
