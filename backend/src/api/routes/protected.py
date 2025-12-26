"""Protected view API routes.

Endpoints for PIN verification and protected view access.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.protected_view import ProtectedViewConfig
from src.schemas.protected import (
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
    summary="Verify PIN for protected view",
    description="Verifies PIN to access a protected view. No lockout policy.",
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
) -> VerifyPinResponse:
    """Verify PIN for accessing a protected view.

    Args:
        view_name: Name of the protected view to access.
        request: PIN verification request containing the PIN.
        db: Database session.

    Returns:
        VerifyPinResponse indicating if PIN is valid.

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
    is_valid = pin_service.verify_view_pin(db, view_name, request.pin)

    return VerifyPinResponse(valid=is_valid)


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
