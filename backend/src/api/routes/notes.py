"""Notes API endpoints.

Provides CRUD endpoints for managing notes/memos.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.note import Note as NoteModel
from src.schemas.note import (
    CreateNoteRequest,
    Note,
    NotesResponse,
    UpdateNoteRequest,
)

router = APIRouter(prefix="/notes", tags=["Notes"])


@router.get(
    "",
    response_model=NotesResponse,
    summary="Get all notes",
    description="Returns all notes in display order",
)
async def get_notes(
    db: Annotated[Session, Depends(get_db)],
) -> NotesResponse:
    """Get all notes ordered by position.

    Args:
        db: Database session.

    Returns:
        NotesResponse containing all notes.
    """
    notes = (
        db.query(NoteModel)
        .order_by(NoteModel.position, NoteModel.created_at.desc())
        .all()
    )

    note_schemas = [
        Note(
            id=note.id,
            content=note.content,
            color=note.color,
            position=note.position,
            created_at=note.created_at,
        )
        for note in notes
    ]

    return NotesResponse(notes=note_schemas)


@router.post(
    "",
    response_model=Note,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new note",
    description="Creates a new note/memo",
)
async def create_note(
    request: CreateNoteRequest,
    db: Annotated[Session, Depends(get_db)],
) -> Note:
    """Create a new note.

    Args:
        request: Note creation request.
        db: Database session.

    Returns:
        Created note.
    """
    # Get the current max position to add new note at the end
    max_position = db.query(NoteModel.position).order_by(NoteModel.position.desc()).first()
    new_position = (max_position[0] + 1) if max_position else 0

    note = NoteModel(
        content=request.content,
        color=request.color,
        position=new_position,
    )

    db.add(note)
    db.commit()
    db.refresh(note)

    return Note(
        id=note.id,
        content=note.content,
        color=note.color,
        position=note.position,
        created_at=note.created_at,
    )


@router.put(
    "/{note_id}",
    response_model=Note,
    summary="Update a note",
    description="Updates an existing note",
)
async def update_note(
    note_id: str,
    request: UpdateNoteRequest,
    db: Annotated[Session, Depends(get_db)],
) -> Note:
    """Update an existing note.

    Args:
        note_id: Note UUID.
        request: Note update request.
        db: Database session.

    Returns:
        Updated note.

    Raises:
        HTTPException: If note not found.
    """
    note = db.query(NoteModel).filter(NoteModel.id == note_id).first()

    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found",
        )

    # Update fields if provided
    if request.content is not None:
        note.content = request.content
    if request.color is not None:
        note.color = request.color
    if request.position is not None:
        note.position = request.position

    db.commit()
    db.refresh(note)

    return Note(
        id=note.id,
        content=note.content,
        color=note.color,
        position=note.position,
        created_at=note.created_at,
    )


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a note",
    description="Deletes a note",
)
async def delete_note(
    note_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Delete a note.

    Args:
        note_id: Note UUID.
        db: Database session.

    Raises:
        HTTPException: If note not found.
    """
    note = db.query(NoteModel).filter(NoteModel.id == note_id).first()

    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found",
        )

    db.delete(note)
    db.commit()
