"""UI configuration module.

Loads configuration from YAML file with environment variable overrides.
"""

from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class BackendConfig(BaseModel):
    """Backend connection configuration."""

    url: str = "http://localhost:8000/api"
    timeout_seconds: int = 5
    retry_count: int = 3


class DisplayConfig(BaseModel):
    """Display configuration."""

    density: str = "standard"  # "compact" or "standard"
    inactivity_timeout: int = 120  # seconds
    fullscreen: bool = True


class PresenceConfig(BaseModel):
    """PIR sensor configuration."""

    gpio_pin: int = 17
    timeout_seconds: int = 30
    enabled: bool = True


class BrightnessConfig(BaseModel):
    """Display brightness configuration."""

    ambient: int = 20  # 0-255
    active: int = 180  # 0-255
    enabled: bool = True


class NightModeConfig(BaseModel):
    """Night mode schedule configuration."""

    enabled: bool = False
    start_time: str = "22:00"
    end_time: str = "07:00"
    brightness: int = 10


class CacheConfig(BaseModel):
    """Local cache configuration."""

    directory: str = "/var/cache/homedashboard"
    events_ttl_minutes: int = 30
    weather_ttl_minutes: int = 120
    temperature_ttl_seconds: int = 90


class ThemeConfig(BaseModel):
    """Theme configuration."""

    mode: str = "light"  # "light" or "dark"


class Settings(BaseSettings):
    """Application settings loaded from config file and environment."""

    backend: BackendConfig = Field(default_factory=BackendConfig)
    display: DisplayConfig = Field(default_factory=DisplayConfig)
    presence: PresenceConfig = Field(default_factory=PresenceConfig)
    brightness: BrightnessConfig = Field(default_factory=BrightnessConfig)
    night_mode: NightModeConfig = Field(default_factory=NightModeConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    theme: ThemeConfig = Field(default_factory=ThemeConfig)

    class Config:
        env_prefix = "HOMEDASHBOARD_UI_"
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
        # Look for config.yaml in current directory or ui directory
        possible_paths = [
            Path("config.yaml"),
            Path("ui/config.yaml"),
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


def get_cache_path() -> Path:
    """Get cache directory path, creating it if needed."""
    settings = get_settings()
    cache_path = Path(settings.cache.directory)

    # Try to create cache directory, fall back to user cache if permission denied
    try:
        cache_path.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        cache_path = Path.home() / ".cache" / "homedashboard"
        cache_path.mkdir(parents=True, exist_ok=True)

    return cache_path
