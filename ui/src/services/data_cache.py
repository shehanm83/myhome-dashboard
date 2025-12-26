"""Local data cache service.

Provides caching for API responses to survive backend outages.
Includes staleness tracking with 3x update interval threshold.
"""

import json
import logging
import time
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Set

from PySide6.QtCore import QObject, QTimer, Signal

from src.config import get_cache_path, get_settings

logger = logging.getLogger(__name__)


class CacheEntry:
    """Represents a cached data entry with metadata."""

    def __init__(
        self,
        data: Any,
        fetched_at: float,
        ttl_seconds: float,
    ) -> None:
        """Initialize cache entry.

        Args:
            data: Cached data.
            fetched_at: Unix timestamp when data was fetched.
            ttl_seconds: Time-to-live in seconds.
        """
        self.data = data
        self.fetched_at = fetched_at
        self.ttl_seconds = ttl_seconds

    @property
    def age_seconds(self) -> float:
        """Get the age of this cache entry in seconds."""
        return time.time() - self.fetched_at

    @property
    def is_expired(self) -> bool:
        """Check if this cache entry has expired."""
        return self.age_seconds > self.ttl_seconds

    @property
    def is_stale(self) -> bool:
        """Check if this cache entry is stale (3x TTL threshold)."""
        return self.age_seconds > (self.ttl_seconds * 3)

    @property
    def staleness_ratio(self) -> float:
        """Get the staleness ratio (1.0 = fresh, >1.0 = stale)."""
        if self.ttl_seconds > 0:
            return self.age_seconds / self.ttl_seconds
        return float("inf")

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "data": self.data,
            "fetched_at": self.fetched_at,
            "ttl_seconds": self.ttl_seconds,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "CacheEntry":
        """Create from dictionary."""
        return cls(
            data=d["data"],
            fetched_at=d["fetched_at"],
            ttl_seconds=d["ttl_seconds"],
        )


class DataCache(QObject):
    """Local cache service for API data.

    Stores data locally to survive backend outages and provides
    staleness indicators based on 3x update interval threshold.

    Signals:
        data_stale: Emitted when cached data becomes stale (3x TTL).
        data_fresh: Emitted when data is refreshed.
        cache_cleared: Emitted when cache is cleared.
        staleness_changed: Emitted when any staleness status changes.
    """

    data_stale = Signal(str)  # Cache key
    data_fresh = Signal(str)  # Cache key
    cache_cleared = Signal()
    staleness_changed = Signal(set)  # Set of stale keys

    # Cache keys
    KEY_EVENTS = "events"
    KEY_REMINDERS = "reminders"
    KEY_WEATHER = "weather"
    KEY_TEMPERATURE = "temperature"
    KEY_NOTES = "notes"
    KEY_SETTINGS = "settings"

    # Staleness multiplier (data is stale after 3x TTL)
    STALENESS_MULTIPLIER = 3.0

    # Staleness check interval (seconds)
    STALENESS_CHECK_INTERVAL = 30

    def __init__(self, parent: Optional[QObject] = None) -> None:
        """Initialize the data cache.

        Args:
            parent: Parent QObject.
        """
        super().__init__(parent)

        self._cache_dir = get_cache_path()
        self._memory_cache: Dict[str, CacheEntry] = {}
        self._stale_keys: Set[str] = set()
        self._staleness_callbacks: Dict[str, Callable[[str, bool], None]] = {}

        # Load TTL settings
        settings = get_settings()
        self._ttl_map = {
            self.KEY_EVENTS: settings.cache.events_ttl_minutes * 60,
            self.KEY_REMINDERS: settings.cache.events_ttl_minutes * 60,
            self.KEY_WEATHER: settings.cache.weather_ttl_minutes * 60,
            self.KEY_TEMPERATURE: settings.cache.temperature_ttl_seconds,
            self.KEY_NOTES: settings.cache.events_ttl_minutes * 60,
            self.KEY_SETTINGS: 3600,  # 1 hour
        }

        # Load persisted cache
        self._load_from_disk()

        # Staleness check timer
        self._staleness_timer = QTimer(self)
        self._staleness_timer.timeout.connect(self._check_staleness)
        self._staleness_timer.start(self.STALENESS_CHECK_INTERVAL * 1000)

    def _get_cache_file(self, key: str) -> Path:
        """Get the cache file path for a key."""
        return self._cache_dir / f"{key}.json"

    def _load_from_disk(self) -> None:
        """Load cached data from disk."""
        for key in self._ttl_map:
            cache_file = self._get_cache_file(key)
            if cache_file.exists():
                try:
                    with open(cache_file) as f:
                        data = json.load(f)
                        entry = CacheEntry.from_dict(data)
                        self._memory_cache[key] = entry
                        logger.debug(f"Loaded cache: {key}")
                except Exception as e:
                    logger.warning(f"Failed to load cache {key}: {e}")

    def _save_to_disk(self, key: str, entry: CacheEntry) -> None:
        """Save cache entry to disk."""
        cache_file = self._get_cache_file(key)
        try:
            with open(cache_file, "w") as f:
                json.dump(entry.to_dict(), f)
        except Exception as e:
            logger.warning(f"Failed to save cache {key}: {e}")

    def get(self, key: str) -> Optional[Any]:
        """Get cached data by key.

        Args:
            key: Cache key.

        Returns:
            Cached data or None if not found.
        """
        entry = self._memory_cache.get(key)
        if entry is None:
            return None

        # Emit stale signal if needed
        if entry.is_stale:
            self.data_stale.emit(key)

        return entry.data

    def get_entry(self, key: str) -> Optional[CacheEntry]:
        """Get cache entry with metadata.

        Args:
            key: Cache key.

        Returns:
            CacheEntry or None if not found.
        """
        return self._memory_cache.get(key)

    def set(self, key: str, data: Any) -> None:
        """Store data in cache.

        Args:
            key: Cache key.
            data: Data to cache.
        """
        ttl = self._ttl_map.get(key, 300)  # Default 5 min
        entry = CacheEntry(
            data=data,
            fetched_at=time.time(),
            ttl_seconds=ttl,
        )

        self._memory_cache[key] = entry
        self._save_to_disk(key, entry)

        # Mark as fresh if was stale
        if key in self._stale_keys:
            self._stale_keys.remove(key)
            self.data_fresh.emit(key)
            self.staleness_changed.emit(self._stale_keys.copy())
            logger.debug(f"Data freshened: {key}")

        logger.debug(f"Cached: {key}")

    def _check_staleness(self) -> None:
        """Check all cache entries for staleness.

        Called periodically to detect when data becomes stale.
        """
        changed = False
        for key in self._ttl_map:
            entry = self._memory_cache.get(key)
            is_stale = entry is None or entry.is_stale

            if is_stale and key not in self._stale_keys:
                # Became stale
                self._stale_keys.add(key)
                self.data_stale.emit(key)
                changed = True
                logger.debug(f"Data became stale: {key}")

            elif not is_stale and key in self._stale_keys:
                # Became fresh
                self._stale_keys.remove(key)
                self.data_fresh.emit(key)
                changed = True
                logger.debug(f"Data became fresh: {key}")

        if changed:
            self.staleness_changed.emit(self._stale_keys.copy())

    def is_fresh(self, key: str) -> bool:
        """Check if cached data is fresh (not expired).

        Args:
            key: Cache key.

        Returns:
            True if data exists and is not expired.
        """
        entry = self._memory_cache.get(key)
        return entry is not None and not entry.is_expired

    def is_stale(self, key: str) -> bool:
        """Check if cached data is stale (3x TTL).

        Args:
            key: Cache key.

        Returns:
            True if data is stale or missing.
        """
        entry = self._memory_cache.get(key)
        return entry is None or entry.is_stale

    def get_staleness(self, key: str) -> float:
        """Get staleness ratio for cached data.

        Args:
            key: Cache key.

        Returns:
            Staleness ratio (1.0 = fresh, >1.0 = increasingly stale).
        """
        entry = self._memory_cache.get(key)
        if entry is None:
            return float("inf")
        return entry.staleness_ratio

    def invalidate(self, key: str) -> None:
        """Invalidate cached data.

        Args:
            key: Cache key to invalidate.
        """
        if key in self._memory_cache:
            del self._memory_cache[key]

            cache_file = self._get_cache_file(key)
            if cache_file.exists():
                cache_file.unlink()

            logger.debug(f"Invalidated cache: {key}")

    def clear(self) -> None:
        """Clear all cached data."""
        self._memory_cache.clear()

        for key in self._ttl_map:
            cache_file = self._get_cache_file(key)
            if cache_file.exists():
                cache_file.unlink()

        self.cache_cleared.emit()
        logger.info("Cache cleared")

    def get_or_fetch(
        self,
        key: str,
        fetch_func,
        force_refresh: bool = False,
    ) -> Optional[Any]:
        """Get cached data or fetch from source.

        Args:
            key: Cache key.
            fetch_func: Function to call if cache miss or expired.
            force_refresh: If True, always fetch fresh data.

        Returns:
            Data from cache or fetch function.
        """
        # Check cache first
        if not force_refresh and self.is_fresh(key):
            return self.get(key)

        # Fetch fresh data
        try:
            data = fetch_func()
            if data is not None:
                self.set(key, data)
            return data
        except Exception as e:
            logger.warning(f"Fetch failed for {key}: {e}")
            # Return stale data if available
            return self.get(key)

    @property
    def stale_keys(self) -> Set[str]:
        """Get the set of currently stale cache keys.

        Returns:
            Set of cache keys that are stale (3x TTL).
        """
        return self._stale_keys.copy()

    def stop_staleness_checking(self) -> None:
        """Stop the periodic staleness check timer."""
        if self._staleness_timer.isActive():
            self._staleness_timer.stop()

    def start_staleness_checking(self) -> None:
        """Start the periodic staleness check timer."""
        if not self._staleness_timer.isActive():
            self._staleness_timer.start(self.STALENESS_CHECK_INTERVAL * 1000)
