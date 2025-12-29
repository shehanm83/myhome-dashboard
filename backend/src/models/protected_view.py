"""ProtectedViewConfig model.

Stores PIN protection configuration for sensitive views.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, UUIDMixin


class ProtectedViewConfig(Base, UUIDMixin, TimestampMixin):
    """PIN protection configuration for sensitive views.

    Stores bcrypt-hashed PINs for views that require authentication.
    Each view can have at most one PIN configured.

    Supports lockout after consecutive failed attempts:
    - After 5 failed attempts, view is locked for 5 minutes
    - Successful verification resets the counter

    Attributes:
        id: Unique identifier (UUID).
        view_name: Unique identifier for the protected view.
        pin_hash: Bcrypt-hashed PIN (never store plaintext).
        failed_attempts: Count of consecutive failed PIN attempts.
        locked_until: Timestamp when lockout expires (None = not locked).
        created_at: When the protection was configured.
        updated_at: When the PIN was last changed.
    """

    __tablename__ = "protected_view_configs"

    # Lockout configuration
    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_DURATION_SECONDS = 300  # 5 minutes

    view_name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    pin_hash: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
    )
    failed_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    locked_until: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
    )

    # Valid view names for PIN protection
    VALID_VIEWS = frozenset({"budget", "private_notes"})

    def __repr__(self) -> str:
        """String representation."""
        return f"<ProtectedViewConfig(view_name={self.view_name!r})>"
