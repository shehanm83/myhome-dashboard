# Home Dashboard Backend

FastAPI backend service for the Home Information Dashboard.

## Overview

This backend provides REST APIs for:
- Calendar event management (local storage)
- Weather data (Open-Meteo API)
- Temperature sensor readings
- Notes and reminders management
- PIN-protected view authentication
- System settings

## Requirements

- Python 3.11+
- Raspberry Pi 4 (recommended)
- SQLite database

## Quick Start

### 1. Create Virtual Environment

```bash
cd backend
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

### 4. Initialize Database

```bash
python -m src.models.init_db
```

### 5. Run Development Server

```bash
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

## Configuration

Copy `config.example.yaml` to `config.yaml` and configure:

- **database.path**: SQLite database path
- **weather.latitude/longitude**: Location for weather data
- **temperature_sensor**: Sensor configuration

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## Production Deployment

### 1. Install Service

```bash
sudo cp deploy/homedashboard-backend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable homedashboard-backend
sudo systemctl start homedashboard-backend
```

### 2. Check Status

```bash
sudo systemctl status homedashboard-backend
sudo journalctl -u homedashboard-backend -f
```

## Directory Structure

```
backend/
├── src/
│   ├── api/           # FastAPI routes
│   ├── models/        # SQLAlchemy models
│   ├── schemas/       # Pydantic schemas
│   ├── services/      # Business logic
│   └── config.py      # Configuration
├── tests/
├── deploy/            # Deployment files
├── requirements.txt
└── config.example.yaml
```

## Testing

```bash
pytest
pytest --cov=src tests/
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| HID_CONFIG_PATH | Config file path | config.yaml |
| HID_DB_PATH | Database file path | data/homedashboard.db |
| HID_LOG_LEVEL | Logging level | INFO |
| HID_LOG_JSON | JSON log format | false |
