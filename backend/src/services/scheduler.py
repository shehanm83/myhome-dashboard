"""Background task scheduler for periodic operations.

Handles scheduling of:
- Google Calendar sync (5-10 minute intervals)
- Temperature readings (15-30 second intervals)
- Data cleanup tasks
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Callable, Optional

from src.database import get_db_context
from src.services.calendar_sync import CalendarSyncService, get_sync_interval_with_jitter
from src.services.temperature import TemperatureService
from src.services.weather_sync import WeatherSyncService

logger = logging.getLogger(__name__)


class SchedulerTask:
    """Represents a scheduled background task."""

    def __init__(
        self,
        name: str,
        func: Callable,
        interval_seconds: int,
        jitter_func: Optional[Callable[[], int]] = None,
    ):
        """Initialize a scheduler task.

        Args:
            name: Task name for logging.
            func: Function to execute (can be sync or async).
            interval_seconds: Base interval between executions.
            jitter_func: Optional function to get interval with jitter.
        """
        self.name = name
        self.func = func
        self.base_interval = interval_seconds
        self.jitter_func = jitter_func
        self._running = False
        self._task: Optional[asyncio.Task] = None

    @property
    def interval(self) -> int:
        """Get current interval (with jitter if configured)."""
        if self.jitter_func:
            return self.jitter_func()
        return self.base_interval


class BackgroundScheduler:
    """Scheduler for running background tasks periodically.

    Manages the lifecycle of background tasks including:
    - Starting/stopping tasks
    - Error handling with retry
    - Graceful shutdown
    """

    def __init__(self):
        """Initialize the background scheduler."""
        self._tasks: list[SchedulerTask] = []
        self._running = False
        self._task_handles: list[asyncio.Task] = []

    def add_task(self, task: SchedulerTask) -> None:
        """Add a task to the scheduler.

        Args:
            task: SchedulerTask to add.
        """
        self._tasks.append(task)
        logger.info(f"Added scheduler task: {task.name}")

    async def start(self) -> None:
        """Start all scheduled tasks."""
        if self._running:
            logger.warning("Scheduler already running")
            return

        self._running = True
        logger.info(f"Starting background scheduler with {len(self._tasks)} tasks")

        for task in self._tasks:
            handle = asyncio.create_task(self._run_task_loop(task))
            self._task_handles.append(handle)

    async def stop(self) -> None:
        """Stop all scheduled tasks gracefully."""
        if not self._running:
            return

        logger.info("Stopping background scheduler")
        self._running = False

        # Cancel all tasks
        for handle in self._task_handles:
            handle.cancel()

        # Wait for cancellation with timeout
        if self._task_handles:
            await asyncio.gather(*self._task_handles, return_exceptions=True)

        self._task_handles.clear()
        logger.info("Background scheduler stopped")

    async def _run_task_loop(self, task: SchedulerTask) -> None:
        """Run a task in a loop with error handling.

        Args:
            task: Task to run.
        """
        consecutive_failures = 0
        max_failures = 5

        while self._running:
            try:
                # Execute the task
                if asyncio.iscoroutinefunction(task.func):
                    await task.func()
                else:
                    await asyncio.get_event_loop().run_in_executor(None, task.func)

                consecutive_failures = 0
                logger.debug(f"Task {task.name} completed successfully")

            except asyncio.CancelledError:
                logger.info(f"Task {task.name} cancelled")
                break

            except Exception as e:
                consecutive_failures += 1
                logger.error(
                    f"Task {task.name} failed ({consecutive_failures}/{max_failures}): {e}"
                )

                if consecutive_failures >= max_failures:
                    logger.error(
                        f"Task {task.name} exceeded max failures, pausing for extended period"
                    )
                    await asyncio.sleep(300)  # 5 minutes
                    consecutive_failures = 0

            # Wait for next interval
            interval = task.interval
            logger.debug(f"Task {task.name} sleeping for {interval}s")
            await asyncio.sleep(interval)


# Singleton scheduler instance
_scheduler: Optional[BackgroundScheduler] = None


def get_scheduler() -> BackgroundScheduler:
    """Get the global scheduler instance."""
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler()
    return _scheduler


def sync_calendar_task() -> None:
    """Background task to sync Google Calendar.

    Uses database context manager for session management.
    """
    with get_db_context() as db:
        service = CalendarSyncService(db)

        if not service.is_authenticated:
            logger.warning("Google Calendar not authenticated, skipping sync")
            return

        try:
            results = service.sync_calendar()
            logger.info(
                f"Calendar sync: {results['synced']} synced, "
                f"{results['deleted']} deleted"
            )
            if results["errors"]:
                for error in results["errors"]:
                    logger.error(f"Calendar sync error: {error}")
        except Exception as e:
            logger.error(f"Calendar sync task failed: {e}")


def record_temperature_task() -> None:
    """Background task to record temperature readings.

    Uses database context manager for session management.
    """
    with get_db_context() as db:
        # Use simulation mode if sensor not available
        service = TemperatureService(db, simulation_mode=True)

        try:
            reading = service.record_reading()
            if reading:
                logger.debug(f"Recorded temperature: {reading.value_celsius}°C")
            else:
                logger.warning("Failed to record temperature reading")
        except Exception as e:
            logger.error(f"Temperature recording task failed: {e}")


def cleanup_temperature_task() -> None:
    """Background task to clean up old temperature readings.

    Runs less frequently to remove readings older than 24 hours.
    """
    with get_db_context() as db:
        service = TemperatureService(db)

        try:
            deleted = service.cleanup_old_readings(retain_hours=24)
            if deleted > 0:
                logger.info(f"Cleaned up {deleted} old temperature readings")
        except Exception as e:
            logger.error(f"Temperature cleanup task failed: {e}")


def sync_weather_task() -> None:
    """Background task to sync weather data from Open-Meteo.

    Fetches current weather and 5-day forecast every 30-60 minutes.
    """
    with get_db_context() as db:
        service = WeatherSyncService(db)

        try:
            weather = service.sync_weather()
            if weather:
                logger.info(
                    f"Weather sync: {weather.current_temp}°C, "
                    f"{weather.current_condition}"
                )
            else:
                logger.warning("Weather sync returned no data")
        except Exception as e:
            logger.error(f"Weather sync task failed: {e}")
        finally:
            service.close()


def setup_default_tasks(scheduler: BackgroundScheduler) -> None:
    """Configure the scheduler with default tasks.

    Args:
        scheduler: BackgroundScheduler instance to configure.
    """
    # Calendar sync: every 5 minutes with jitter
    calendar_task = SchedulerTask(
        name="calendar_sync",
        func=sync_calendar_task,
        interval_seconds=300,  # 5 minutes base
        jitter_func=lambda: get_sync_interval_with_jitter(5),
    )
    scheduler.add_task(calendar_task)

    # Temperature recording: every 30 seconds
    temperature_task = SchedulerTask(
        name="temperature_record",
        func=record_temperature_task,
        interval_seconds=30,
    )
    scheduler.add_task(temperature_task)

    # Temperature cleanup: every hour
    cleanup_task = SchedulerTask(
        name="temperature_cleanup",
        func=cleanup_temperature_task,
        interval_seconds=3600,
    )
    scheduler.add_task(cleanup_task)

    # Weather sync: every 30 minutes
    weather_task = SchedulerTask(
        name="weather_sync",
        func=sync_weather_task,
        interval_seconds=1800,  # 30 minutes
    )
    scheduler.add_task(weather_task)

    logger.info("Default scheduler tasks configured")
