"""Pydantic schemas for Note API endpoints.

Provides request and response schemas for notes/memos.
"""

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


# Hex color pattern
HEX_COLOR_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")


class NoteBase(BaseModel):
    """Base schema for Note data."""

    content: str = Field(
        ..., min_length=1, max_length=1000, description="Note text content"
    )
    color: str = Field(
        default="#FFEB3B",
        description="Hex color code for the sticky note",
    )

    @field_validator("color")
    @classmethod
    def validate_color(cls, v: str) -> str:
        """Validate hex color format."""
        if not HEX_COLOR_PATTERN.match(v):
            raise ValueError("Color must be a valid hex color code (e.g., #FFEB3B)")
        return v.upper()


class CreateNoteRequest(NoteBase):
    """Request schema for creating a note."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "content": "Don't forget to buy milk!",
                "color": "#FFEB3B",
            }
        }
    )


class UpdateNoteRequest(BaseModel):
    """Request schema for updating a note."""

    content: Optional[str] = Field(
        default=None, min_length=1, max_length=1000, description="Note text content"
    )
    color: Optional[str] = Field(
        default=None, description="Hex color code for the sticky note"
    )
    position: Optional[int] = Field(
        default=None, ge=0, description="Display order position"
    )

    @field_validator("color")
    @classmethod
    def validate_color(cls, v: Optional[str]) -> Optional[str]:
        """Validate hex color format."""
        if v is not None and not HEX_COLOR_PATTERN.match(v):
            raise ValueError("Color must be a valid hex color code (e.g., #FFEB3B)")
        return v.upper() if v else v

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "content": "Updated note content",
                "color": "#4CAF50",
                "position": 0,
            }
        }
    )


class Note(NoteBase):
    """Response schema for a Note."""

    id: str = Field(..., description="Note unique identifier (UUID)")
    position: int = Field(default=0, ge=0, description="Display order position")
    created_at: datetime = Field(..., description="Creation timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "content": "Don't forget to buy milk!",
                "color": "#FFEB3B",
                "position": 0,
                "created_at": "2025-12-26T10:00:00Z",
            }
        },
    )


class NotesResponse(BaseModel):
    """Response schema for listing notes."""

    notes: list[Note] = Field(default_factory=list, description="List of notes")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "notes": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "content": "Don't forget to buy milk!",
                        "color": "#FFEB3B",
                        "position": 0,
                        "created_at": "2025-12-26T10:00:00Z",
                    },
                    {
                        "id": "223e4567-e89b-12d3-a456-426614174001",
                        "content": "Call mom",
                        "color": "#4CAF50",
                        "position": 1,
                        "created_at": "2025-12-26T09:00:00Z",
                    },
                ]
            }
        }
    )
