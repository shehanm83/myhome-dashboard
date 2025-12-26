"""Pytest configuration for UI tests."""

import os
import sys
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock, patch

import pytest

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture(scope="session")
def qapp_args():
    """Arguments for QApplication."""
    return ["--platform", "offscreen"]


@pytest.fixture(scope="session")
def qapp(qapp_args):
    """Create QApplication for testing.

    Uses offscreen platform to run without display.
    """
    # Set offscreen platform for headless testing
    os.environ["QT_QPA_PLATFORM"] = "offscreen"

    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    if app is None:
        app = QApplication(qapp_args)

    yield app

    # Don't quit the app here as pytest-qt manages it


@pytest.fixture
def mock_api_client():
    """Mock API client for testing without backend."""
    with patch("src.services.api_client.APIClient") as mock:
        client = MagicMock()
        mock.return_value = client

        # Default successful responses
        client.get_health.return_value = {"status": "ok"}
        client.get_today.return_value = {
            "events": [],
            "reminders": [],
            "temperature": None,
        }
        client.get_weather.return_value = None
        client.get_notes.return_value = []

        yield client


@pytest.fixture
def mock_presence_detector():
    """Mock presence detector for testing without GPIO."""
    with patch("src.services.presence.PresenceDetector") as mock:
        detector = MagicMock()
        mock.return_value = detector
        detector.is_present.return_value = True
        yield detector


@pytest.fixture
def mock_brightness_controller():
    """Mock brightness controller for testing without hardware."""
    with patch("src.controllers.brightness.BrightnessController") as mock:
        controller = MagicMock()
        mock.return_value = controller
        controller.current_brightness = 180
        yield controller


@pytest.fixture
def sample_events() -> list:
    """Sample calendar events for testing."""
    return [
        {
            "id": "event1",
            "title": "Morning Meeting",
            "start_time": "2025-12-26T09:00:00Z",
            "end_time": "2025-12-26T10:00:00Z",
            "all_day": False,
        },
        {
            "id": "event2",
            "title": "Lunch",
            "start_time": "2025-12-26T12:00:00Z",
            "end_time": "2025-12-26T13:00:00Z",
            "all_day": False,
        },
    ]


@pytest.fixture
def sample_reminders() -> list:
    """Sample reminders for testing."""
    return [
        {
            "id": "reminder1",
            "message": "Pick up groceries",
            "due_at": "2025-12-26T17:00:00Z",
            "is_active": True,
        },
    ]


@pytest.fixture
def sample_weather() -> dict:
    """Sample weather data for testing."""
    return {
        "current_temp": 15.5,
        "current_condition": "partly_cloudy",
        "forecast": [
            {"date": "2025-12-26", "temp_max": 18.0, "temp_min": 10.0, "condition": "sunny"},
            {"date": "2025-12-27", "temp_max": 16.0, "temp_min": 8.0, "condition": "cloudy"},
        ],
    }


@pytest.fixture
def test_config() -> dict:
    """Test configuration dictionary."""
    return {
        "backend": {
            "url": "http://localhost:8000/api",
            "timeout_seconds": 5,
        },
        "display": {
            "density": "standard",
            "inactivity_timeout": 120,
            "fullscreen": False,
        },
        "presence": {
            "enabled": False,  # Disable for tests
        },
        "brightness": {
            "enabled": False,  # Disable for tests
        },
    }
