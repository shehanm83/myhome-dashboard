"""ProtectedViewConfig model.

Stores PIN protection configuration for sensitive views.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, UUIDMixin


class ProtectedViewConfig(Base, UUIDMixin, TimestampMixin):
    """PIN protection configuration for sensitive views.

    Stores bcrypt-hashed PINs for views that require authentication.
    Each view can have at most one PIN configured.

    Attributes:
        id: Unique identifier (UUID).
        view_name: Unique identifier for the protected view.
        pin_hash: Bcrypt-hashed PIN (never store plaintext).
        created_at: When the protection was configured.
        updated_at: When the PIN was last changed.
    """

    __tablename__ = "protected_view_configs"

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

    # Valid view names for PIN protection
    VALID_VIEWS = frozenset({"budget", "private_notes"})

    def __repr__(self) -> str:
        """String representation."""
        return f"<ProtectedViewConfig(view_name={self.view_name!r})>"
