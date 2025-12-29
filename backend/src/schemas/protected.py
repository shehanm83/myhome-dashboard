"""Pydantic schemas for PIN verification.

Defines request and response schemas for protected view authentication.
"""

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class VerifyPinRequest(BaseModel):
    """Request schema for PIN verification.

    Attributes:
        pin: 4-6 digit PIN to verify.
    """

    pin: str = Field(
        ...,
        min_length=4,
        max_length=6,
        description="4-6 digit PIN",
    )

    @field_validator("pin")
    @classmethod
    def validate_pin_format(cls, v: str) -> str:
        """Ensure PIN contains only digits."""
        if not re.match(r"^\d{4,6}$", v):
            raise ValueError("PIN must be 4-6 digits")
        return v


class VerifyPinResponse(BaseModel):
    """Response schema for PIN verification.

    Attributes:
        valid: True if PIN was correct, False otherwise.
        remaining_attempts: Remaining attempts before lockout (only on failure).
        message: Human-readable message.
    """

    valid: bool
    remaining_attempts: int | None = Field(
        None, description="Remaining attempts before lockout (only on failure)"
    )
    message: str | None = Field(None, description="Human-readable message")


class SetPinRequest(BaseModel):
    """Request schema for setting a new PIN.

    Attributes:
        pin: New 4-6 digit PIN to set.
    """

    pin: str = Field(
        ...,
        min_length=4,
        max_length=6,
        description="4-6 digit PIN",
    )

    @field_validator("pin")
    @classmethod
    def validate_pin_format(cls, v: str) -> str:
        """Ensure PIN contains only digits."""
        if not re.match(r"^\d{4,6}$", v):
            raise ValueError("PIN must be 4-6 digits")
        return v


class ProtectedViewConfigResponse(BaseModel):
    """Response schema for protected view configuration.

    Attributes:
        view_name: Name of the protected view.
        is_configured: True if a PIN has been set for this view.
    """

    view_name: str
    is_configured: bool


# Valid view names that can be protected
ValidViewName = Literal["budget", "private_notes"]


class LockoutResponse(BaseModel):
    """Response schema for lockout status (429 response).

    Attributes:
        locked: Always true for lockout response.
        locked_until: When the lockout expires (ISO 8601 format).
        remaining_seconds: Seconds until lockout expires.
        message: Human-readable lockout message.
    """

    locked: bool = Field(True, description="Always true for lockout response")
    locked_until: str = Field(..., description="When the lockout expires (ISO 8601)")
    remaining_seconds: int = Field(..., description="Seconds until lockout expires")
    message: str = Field(..., description="Human-readable lockout message")
