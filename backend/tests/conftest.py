"""Pytest configuration for backend tests."""

import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# Set test environment before importing app modules
os.environ["HOMEDASHBOARD_DATABASE__PATH"] = ":memory:"


@pytest.fixture(scope="session")
def test_db_path() -> Generator[Path, None, None]:
    """Create a temporary database file for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir) / "test.db"


@pytest.fixture(scope="function")
def db_engine(test_db_path: Path):
    """Create a test database engine."""
    engine = create_engine(
        f"sqlite:///{test_db_path}",
        connect_args={"check_same_thread": False},
    )
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine) -> Generator[Session, None, None]:
    """Create a test database session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

    # Import Base here to avoid circular imports
    from src.models.base import Base

    Base.metadata.create_all(bind=db_engine)

    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Create a test client with dependency overrides."""
    from src.api.main import app, get_db

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_event_data() -> dict:
    """Sample event data for testing."""
    return {
        "title": "Test Event",
        "description": "A test event description",
        "start_time": "2025-12-26T10:00:00Z",
        "end_time": "2025-12-26T11:00:00Z",
        "all_day": False,
        "location": "Test Location",
    }


@pytest.fixture
def sample_reminder_data() -> dict:
    """Sample reminder data for testing."""
    return {
        "message": "Test reminder",
        "due_at": "2025-12-27T09:00:00Z",
    }


@pytest.fixture
def sample_note_data() -> dict:
    """Sample note data for testing."""
    return {
        "content": "Test note content",
        "color": "#FFEB3B",
    }
