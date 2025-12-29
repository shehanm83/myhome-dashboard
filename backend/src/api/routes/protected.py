"""Protected view API routes.

Endpoints for PIN verification and protected view access.
"""

import logging
from typing import Annotated, Union

from fastapi import APIRouter, Depends, HTTPException, Path, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.protected_view import ProtectedViewConfig
from src.schemas.protected import (
    LockoutResponse,
    ProtectedViewConfigResponse,
    SetPinRequest,
    VerifyPinRequest,
    VerifyPinResponse,
)
from src.services.pin_service import get_pin_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/protected", tags=["Protected Views"])


@router.post(
    "/{view_name}/verify",
    response_model=VerifyPinResponse,
    responses={
        429: {
            "model": LockoutResponse,
            "description": "Too many failed attempts - locked out",
        },
    },
    summary="Verify PIN for protected view",
    description="Verifies PIN to access a protected view. Implements lockout after 5 failed attempts.",
)
async def verify_pin(
    view_name: Annotated[
        str,
        Path(
            description="Name of the protected view",
            pattern="^(budget|private_notes)$",
        ),
    ],
    request: VerifyPinRequest,
    db: Session = Depends(get_db),
) -> Union[VerifyPinResponse, JSONResponse]:
    """Verify PIN for accessing a protected view.

    Implements lockout policy:
    - After 5 consecutive failed attempts, view is locked for 5 minutes
    - Returns 429 status with lockout info when locked

    Args:
        view_name: Name of the protected view to access.
        request: PIN verification request containing the PIN.
        db: Database session.

    Returns:
        VerifyPinResponse indicating if PIN is valid, or
        LockoutResponse (429) if locked out.

    Raises:
        HTTPException: If view_name is invalid.
    """
    # Validate view name
    if view_name not in ProtectedViewConfig.VALID_VIEWS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid view name: {view_name}",
        )

    pin_service = get_pin_service()
    result = pin_service.verify_view_pin(db, view_name, request.pin)

    # Handle lockout
    if result.is_locked:
        lockout_response = LockoutResponse(
            locked=True,
            locked_until=result.locked_until.isoformat() if result.locked_until else "",
            remaining_seconds=result.remaining_seconds or 0,
            message="Too many failed attempts. Try again in 5 minutes.",
        )
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content=lockout_response.model_dump(),
        )

    # Return verification result
    if result.valid:
        return VerifyPinResponse(
            valid=True,
            message="PIN verified successfully",
        )

    return VerifyPinResponse(
        valid=False,
        remaining_attempts=result.remaining_attempts,
        message=f"Invalid PIN. {result.remaining_attempts} attempts remaining.",
    )


@router.get(
    "/{view_name}/status",
    response_model=ProtectedViewConfigResponse,
    summary="Check if view has PIN protection",
    description="Returns whether a view has PIN protection configured.",
)
async def get_protection_status(
    view_name: Annotated[
        str,
        Path(
            description="Name of the protected view",
            pattern="^(budget|private_notes)$",
        ),
    ],
    db: Session = Depends(get_db),
) -> ProtectedViewConfigResponse:
    """Check if a view has PIN protection configured.

    Args:
        view_name: Name of the view to check.
        db: Database session.

    Returns:
        ProtectedViewConfigResponse with protection status.
    """
    if view_name not in ProtectedViewConfig.VALID_VIEWS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid view name: {view_name}",
        )

    pin_service = get_pin_service()
    is_configured = pin_service.is_view_protected(db, view_name)

    return ProtectedViewConfigResponse(
        view_name=view_name,
        is_configured=is_configured,
    )


@router.post(
    "/{view_name}/set",
    response_model=ProtectedViewConfigResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Set PIN for protected view",
    description="Sets or updates the PIN for a protected view.",
)
async def set_pin(
    view_name: Annotated[
        str,
        Path(
            description="Name of the protected view",
            pattern="^(budget|private_notes)$",
        ),
    ],
    request: SetPinRequest,
    db: Session = Depends(get_db),
) -> ProtectedViewConfigResponse:
    """Set or update PIN for a protected view.

    Args:
        view_name: Name of the view to protect.
        request: Request containing the new PIN.
        db: Database session.

    Returns:
        ProtectedViewConfigResponse confirming protection is configured.
    """
    if view_name not in ProtectedViewConfig.VALID_VIEWS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid view name: {view_name}",
        )

    pin_service = get_pin_service()
    pin_service.set_pin(db, view_name, request.pin)

    logger.info(f"PIN set for view: {view_name}")

    return ProtectedViewConfigResponse(
        view_name=view_name,
        is_configured=True,
    )


@router.delete(
    "/{view_name}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove PIN protection",
    description="Removes PIN protection from a view.",
)
async def remove_pin(
    view_name: Annotated[
        str,
        Path(
            description="Name of the protected view",
            pattern="^(budget|private_notes)$",
        ),
    ],
    db: Session = Depends(get_db),
) -> None:
    """Remove PIN protection from a view.

    Args:
        view_name: Name of the view to unprotect.
        db: Database session.

    Raises:
        HTTPException: If view has no PIN configured.
    """
    if view_name not in ProtectedViewConfig.VALID_VIEWS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid view name: {view_name}",
        )

    pin_service = get_pin_service()
    removed = pin_service.remove_pin(db, view_name)

    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No PIN configured for view: {view_name}",
        )

    logger.info(f"PIN removed for view: {view_name}")
