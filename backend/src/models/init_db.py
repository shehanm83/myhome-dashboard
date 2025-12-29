"""Database initialization script.

Creates all tables and seeds default settings.
"""

import logging

from sqlalchemy.orm import Session

from src.database import SessionLocal, engine
from src.models.base import Base
from src.models.settings import DEFAULT_SETTINGS, SystemSettings

# Import all models to ensure they are registered with Base.metadata
# This is required for create_all to work correctly
from src.models.budget import (  # noqa: F401
    BudgetCategory,
    ElectricityBill,
    MonthlyAllocation,
    Transaction,
    seed_budget_categories,
)
from src.models.event import Event  # noqa: F401
from src.models.note import Note  # noqa: F401
from src.models.protected_view import ProtectedViewConfig  # noqa: F401
from src.models.reminder import Reminder  # noqa: F401
from src.models.settings import SystemSettings  # noqa: F811
from src.models.temperature import TemperatureReading  # noqa: F401
from src.models.weather import WeatherData  # noqa: F401

logger = logging.getLogger(__name__)


def create_tables() -> None:
    """Create all database tables."""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")


def seed_default_settings(db: Session) -> None:
    """Seed default settings if they don't exist.

    Args:
        db: Database session.
    """
    logger.info("Seeding default settings...")

    for key, (default_value, _) in DEFAULT_SETTINGS.items():
        existing = db.query(SystemSettings).filter_by(key=key).first()
        if existing is None:
            setting = SystemSettings(key=key, value=default_value)
            db.add(setting)
            logger.info(f"Added default setting: {key}={default_value}")

    db.commit()
    logger.info("Default settings seeded successfully.")


def init_db() -> None:
    """Initialize the database.

    Creates all tables and seeds default settings and budget categories.
    """
    create_tables()

    with SessionLocal() as db:
        seed_default_settings(db)
        seed_budget_categories(db)


def drop_tables() -> None:
    """Drop all database tables.

    WARNING: This will delete all data!
    """
    logger.warning("Dropping all database tables...")
    Base.metadata.drop_all(bind=engine)
    logger.warning("All database tables dropped.")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    init_db()
    print("Database initialized successfully.")
