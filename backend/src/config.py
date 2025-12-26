"""Backend configuration module.

Loads configuration from YAML file with environment variable overrides.
"""

import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class ServerConfig(BaseModel):
    """Server configuration."""

    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = False


class DatabaseConfig(BaseModel):
    """Database configuration."""

    path: str = "./data/dashboard.db"


class GoogleCalendarConfig(BaseModel):
    """Google Calendar API configuration."""

    credentials_file: str = "credentials.json"
    token_file: str = "token.json"
    sync_interval_minutes: int = 5


class WeatherConfig(BaseModel):
    """Weather API configuration."""

    latitude: Optional[float] = None
    longitude: Optional[float] = None
    sync_interval_minutes: int = 30


class TemperatureConfig(BaseModel):
    """Temperature sensor configuration."""

    sensor_id: str = "room1"
    read_interval_seconds: int = 15


class Settings(BaseSettings):
    """Application settings loaded from config file and environment."""

    server: ServerConfig = Field(default_factory=ServerConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    google_calendar: GoogleCalendarConfig = Field(default_factory=GoogleCalendarConfig)
    weather: WeatherConfig = Field(default_factory=WeatherConfig)
    temperature: TemperatureConfig = Field(default_factory=TemperatureConfig)

    class Config:
        env_prefix = "HOMEDASHBOARD_"
        env_nested_delimiter = "__"


def load_config(config_path: Optional[str] = None) -> Settings:
    """Load configuration from YAML file.

    Args:
        config_path: Path to config file. If None, looks for config.yaml
                    in current directory or parent directories.

    Returns:
        Settings object with loaded configuration.
    """
    if config_path is None:
        # Look for config.yaml in current directory or backend directory
        possible_paths = [
            Path("config.yaml"),
            Path("backend/config.yaml"),
            Path(__file__).parent.parent / "config.yaml",
        ]
        for path in possible_paths:
            if path.exists():
                config_path = str(path)
                break

    config_data = {}
    if config_path and Path(config_path).exists():
        with open(config_path) as f:
            config_data = yaml.safe_load(f) or {}

    return Settings(**config_data)


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create the global settings instance."""
    global _settings
    if _settings is None:
        _settings = load_config()
    return _settings


def get_database_url() -> str:
    """Get SQLite database URL."""
    settings = get_settings()
    db_path = Path(settings.database.path)

    # Ensure data directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    return f"sqlite:///{db_path}"
