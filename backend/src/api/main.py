"""FastAPI application factory.

Creates and configures the FastAPI application instance.
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware import setup_middleware
from src.api.routes import budget, events, health, month, notes, protected, reminders, settings, temperature, today, weather, week
from src.services.scheduler import get_scheduler, setup_default_tasks
from src.database import get_db
from src.models.init_db import init_db

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler.

    Runs startup and shutdown logic for the application.

    Args:
        app: FastAPI application instance.

    Yields:
        None during application runtime.
    """
    # Startup
    logger.info("Starting Home Dashboard Backend...")
    init_db()
    logger.info("Database initialized.")

    # Setup and start background scheduler
    scheduler = get_scheduler()
    setup_default_tasks(scheduler)
    await scheduler.start()
    logger.info("Background scheduler started.")

    yield

    # Shutdown
    logger.info("Shutting down Home Dashboard Backend...")
    await scheduler.stop()
    logger.info("Background scheduler stopped.")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        Configured FastAPI application instance.
    """
    app = FastAPI(
        title="Home Information Dashboard API",
        description="Backend API for the Home Information Dashboard (HID) system",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # Configure CORS for UI device access
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all origins for local network access
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Setup custom middleware
    setup_middleware(app)

    # Include routers with /api prefix
    app.include_router(health.router, prefix="/api")
    app.include_router(settings.router, prefix="/api")
    app.include_router(events.router, prefix="/api")
    app.include_router(today.router, prefix="/api")
    app.include_router(temperature.router, prefix="/api")
    app.include_router(reminders.router, prefix="/api")
    app.include_router(week.router, prefix="/api")
    app.include_router(month.router, prefix="/api")
    app.include_router(weather.router, prefix="/api")
    app.include_router(notes.router, prefix="/api")
    app.include_router(protected.router, prefix="/api")
    app.include_router(budget.router, prefix="/api")

    return app


# Create application instance
app = create_app()


# Re-export get_db for dependency injection in routes
__all__ = ["app", "get_db"]
