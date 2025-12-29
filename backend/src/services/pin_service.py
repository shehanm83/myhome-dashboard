"""PIN hashing service using bcrypt.

Provides secure PIN hashing and verification for protected views.
"""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from sqlalchemy.orm import Session

from src.models.protected_view import ProtectedViewConfig

logger = logging.getLogger(__name__)


@dataclass
class PinVerificationResult:
    """Result of a PIN verification attempt.

    Attributes:
        valid: Whether the PIN was correct.
        is_locked: Whether the view is currently locked.
        locked_until: When the lockout expires (if locked).
        remaining_attempts: Attempts remaining before lockout (if not locked).
        remaining_seconds: Seconds until lockout expires (if locked).
    """

    valid: bool
    is_locked: bool = False
    locked_until: Optional[datetime] = None
    remaining_attempts: Optional[int] = None
    remaining_seconds: Optional[int] = None


class PinService:
    """Service for PIN hashing and verification.

    Uses bcrypt for secure password hashing with configurable work factor.
    Implements lockout policy: 5 failed attempts results in 5-minute lockout.
    """

    # Work factor for bcrypt (12 is a good balance of security and performance)
    BCRYPT_ROUNDS = 12

    def hash_pin(self, pin: str) -> str:
        """Hash a PIN using bcrypt.

        Args:
            pin: Plaintext PIN (4-6 digits).

        Returns:
            Bcrypt hash of the PIN.
        """
        # Convert to bytes for bcrypt
        pin_bytes = pin.encode("utf-8")

        # Generate salt and hash
        salt = bcrypt.gensalt(rounds=self.BCRYPT_ROUNDS)
        hashed = bcrypt.hashpw(pin_bytes, salt)

        return hashed.decode("utf-8")

    def verify_pin(self, pin: str, pin_hash: str) -> bool:
        """Verify a PIN against a bcrypt hash.

        Args:
            pin: Plaintext PIN to verify.
            pin_hash: Bcrypt hash to check against.

        Returns:
            True if PIN matches, False otherwise.
        """
        try:
            pin_bytes = pin.encode("utf-8")
            hash_bytes = pin_hash.encode("utf-8")
            return bcrypt.checkpw(pin_bytes, hash_bytes)
        except (ValueError, AttributeError) as e:
            logger.warning(f"PIN verification error: {e}")
            return False

    def get_view_config(
        self,
        db: Session,
        view_name: str,
    ) -> Optional[ProtectedViewConfig]:
        """Get protected view configuration.

        Args:
            db: Database session.
            view_name: Name of the protected view.

        Returns:
            ProtectedViewConfig if found, None otherwise.
        """
        return (
            db.query(ProtectedViewConfig)
            .filter(ProtectedViewConfig.view_name == view_name)
            .first()
        )

    def is_view_protected(self, db: Session, view_name: str) -> bool:
        """Check if a view has PIN protection configured.

        Args:
            db: Database session.
            view_name: Name of the view to check.

        Returns:
            True if view has a PIN configured, False otherwise.
        """
        return self.get_view_config(db, view_name) is not None

    def set_pin(self, db: Session, view_name: str, pin: str) -> ProtectedViewConfig:
        """Set or update the PIN for a protected view.

        Args:
            db: Database session.
            view_name: Name of the protected view.
            pin: New PIN to set (4-6 digits).

        Returns:
            Updated ProtectedViewConfig.

        Raises:
            ValueError: If view_name is not valid.
        """
        if view_name not in ProtectedViewConfig.VALID_VIEWS:
            raise ValueError(
                f"Invalid view name: {view_name}. "
                f"Valid views: {ProtectedViewConfig.VALID_VIEWS}"
            )

        pin_hash = self.hash_pin(pin)

        # Check if config exists
        config = self.get_view_config(db, view_name)

        if config:
            # Update existing
            config.pin_hash = pin_hash
            logger.info(f"Updated PIN for view: {view_name}")
        else:
            # Create new
            config = ProtectedViewConfig(
                view_name=view_name,
                pin_hash=pin_hash,
            )
            db.add(config)
            logger.info(f"Created PIN protection for view: {view_name}")

        db.commit()
        db.refresh(config)
        return config

    def remove_pin(self, db: Session, view_name: str) -> bool:
        """Remove PIN protection from a view.

        Args:
            db: Database session.
            view_name: Name of the protected view.

        Returns:
            True if PIN was removed, False if not found.
        """
        config = self.get_view_config(db, view_name)

        if config:
            db.delete(config)
            db.commit()
            logger.info(f"Removed PIN protection for view: {view_name}")
            return True

        return False

    def verify_view_pin(
        self,
        db: Session,
        view_name: str,
        pin: str,
    ) -> PinVerificationResult:
        """Verify a PIN for accessing a protected view with lockout support.

        Implements lockout policy:
        - After 5 consecutive failed attempts, view is locked for 5 minutes
        - Successful verification resets the counter
        - During lockout, all attempts are rejected without PIN check

        Args:
            db: Database session.
            view_name: Name of the protected view.
            pin: PIN to verify.

        Returns:
            PinVerificationResult with verification status and lockout info.
        """
        config = self.get_view_config(db, view_name)

        if not config:
            logger.warning(f"No PIN configured for view: {view_name}")
            return PinVerificationResult(valid=False)

        now = datetime.now(timezone.utc)

        # Check if currently locked
        if config.locked_until and config.locked_until > now:
            remaining = int((config.locked_until - now).total_seconds())
            logger.debug(f"View {view_name} is locked for {remaining} more seconds")
            return PinVerificationResult(
                valid=False,
                is_locked=True,
                locked_until=config.locked_until,
                remaining_seconds=remaining,
            )

        # Clear expired lockout
        if config.locked_until and config.locked_until <= now:
            config.locked_until = None
            config.failed_attempts = 0

        # Verify the PIN
        is_valid = self.verify_pin(pin, config.pin_hash)

        if is_valid:
            # Reset failed attempts on success
            config.failed_attempts = 0
            config.locked_until = None
            db.commit()
            logger.debug(f"PIN verified for view: {view_name}")
            return PinVerificationResult(valid=True)

        # Handle failed attempt
        config.failed_attempts += 1
        remaining_attempts = ProtectedViewConfig.MAX_FAILED_ATTEMPTS - config.failed_attempts

        if config.failed_attempts >= ProtectedViewConfig.MAX_FAILED_ATTEMPTS:
            # Lock the view
            config.locked_until = now + timedelta(
                seconds=ProtectedViewConfig.LOCKOUT_DURATION_SECONDS
            )
            remaining_seconds = ProtectedViewConfig.LOCKOUT_DURATION_SECONDS
            db.commit()
            logger.warning(f"View {view_name} locked after {config.failed_attempts} failed attempts")
            return PinVerificationResult(
                valid=False,
                is_locked=True,
                locked_until=config.locked_until,
                remaining_seconds=remaining_seconds,
            )

        db.commit()
        logger.debug(f"Invalid PIN attempt for view: {view_name} ({remaining_attempts} attempts remaining)")
        return PinVerificationResult(
            valid=False,
            remaining_attempts=remaining_attempts,
        )

    def check_lockout_status(
        self,
        db: Session,
        view_name: str,
    ) -> PinVerificationResult:
        """Check lockout status for a view without attempting verification.

        Args:
            db: Database session.
            view_name: Name of the protected view.

        Returns:
            PinVerificationResult with lockout status.
        """
        config = self.get_view_config(db, view_name)

        if not config:
            return PinVerificationResult(valid=False)

        now = datetime.now(timezone.utc)

        if config.locked_until and config.locked_until > now:
            remaining = int((config.locked_until - now).total_seconds())
            return PinVerificationResult(
                valid=False,
                is_locked=True,
                locked_until=config.locked_until,
                remaining_seconds=remaining,
            )

        return PinVerificationResult(
            valid=False,
            remaining_attempts=ProtectedViewConfig.MAX_FAILED_ATTEMPTS - config.failed_attempts,
        )


# Singleton instance
_pin_service: Optional[PinService] = None


def get_pin_service() -> PinService:
    """Get the PIN service singleton.

    Returns:
        PinService instance.
    """
    global _pin_service
    if _pin_service is None:
        _pin_service = PinService()
    return _pin_service
