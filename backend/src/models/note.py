"""Note model for sticky notes/memos.

Stores short text memos for household communication.
"""

from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, UUIDMixin


class Note(Base, UUIDMixin, TimestampMixin):
    """Note/memo for household communication.

    Attributes:
        id: Internal unique identifier (UUID).
        content: Note text content.
        color: Hex color code for the sticky note.
        position: Display order (0 = first/newest).
        created_at: Creation timestamp.
        updated_at: Last update timestamp.
    """

    __tablename__ = "notes"

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    color: Mapped[str] = mapped_column(
        String(7),
        default="#FFEB3B",
        nullable=False,
    )
    position: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    def __repr__(self) -> str:
        content_preview = self.content[:30] + "..." if len(self.content) > 30 else self.content
        return f"<Note(id={self.id!r}, content={content_preview!r}, color={self.color!r})>"
