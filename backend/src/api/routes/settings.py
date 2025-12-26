"""Settings CRUD endpoints.

Provides endpoints for reading and updating system settings.
"""

from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.settings import DEFAULT_SETTINGS, SystemSettings, get_typed_value
from src.schemas.base import SettingsResponse, UpdateSettingsRequest

router = APIRouter(tags=["System"])


def get_all_settings(db: Session) -> dict:
    """Get all settings from database.

    Args:
        db: Database session.

    Returns:
        Dictionary of all settings with typed values.
    """
    settings = db.query(SystemSettings).all()
    result = {}

    # Start with defaults
    for key, (default_value, type_class) in DEFAULT_SETTINGS.items():
        if default_value:
            try:
                result[key] = type_class(default_value)
            except (ValueError, TypeError):
                result[key] = default_value if type_class is str else None
        else:
            result[key] = None

    # Override with database values
    for setting in settings:
        result[setting.key] = get_typed_value(setting.key, setting.value)

    return result


def update_setting(db: Session, key: str, value: str) -> SystemSettings:
    """Update or create a setting.

    Args:
        db: Database session.
        key: Setting key.
        value: Setting value.

    Returns:
        Updated or created SystemSettings instance.
    """
    setting = db.query(SystemSettings).filter_by(key=key).first()

    if setting:
        setting.value = value
    else:
        setting = SystemSettings(key=key, value=value)
        db.add(setting)

    db.commit()
    db.refresh(setting)
    return setting


@router.get(
    "/settings",
    response_model=SettingsResponse,
    summary="Get system settings",
    description="Returns all configurable settings",
)
async def get_settings(
    db: Annotated[Session, Depends(get_db)],
) -> SettingsResponse:
    """Get all system settings.

    Returns current values for all configurable settings.
    """
    settings = get_all_settings(db)
    return SettingsResponse(**settings)


@router.patch(
    "/settings",
    response_model=SettingsResponse,
    summary="Update settings",
    description="Updates one or more settings",
)
async def update_settings(
    request: UpdateSettingsRequest,
    db: Annotated[Session, Depends(get_db)],
) -> SettingsResponse:
    """Update system settings.

    Only provided fields will be updated; others remain unchanged.
    """
    # Get request data, excluding None values
    updates = request.model_dump(exclude_none=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "no_updates",
                "message": "No settings provided to update",
            },
        )

    # Update each provided setting
    for key, value in updates.items():
        update_setting(db, key, str(value))

    # Return updated settings
    settings = get_all_settings(db)
    return SettingsResponse(**settings)


@router.get(
    "/settings/{key}",
    summary="Get single setting",
    description="Returns value for a specific setting",
)
async def get_setting(
    key: str,
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    """Get a single setting by key.

    Args:
        key: Setting key to retrieve.
        db: Database session.

    Returns:
        Dictionary with key and value.

    Raises:
        HTTPException: If setting key is not found.
    """
    if key not in DEFAULT_SETTINGS:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "not_found",
                "message": f"Setting '{key}' not found",
            },
        )

    setting = db.query(SystemSettings).filter_by(key=key).first()

    if setting:
        value = get_typed_value(key, setting.value)
    else:
        default_value, type_class = DEFAULT_SETTINGS[key]
        value = type_class(default_value) if default_value else None

    return {"key": key, "value": value}
