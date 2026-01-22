"""
API routers for reminders endpoints.
"""
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models, schemas, crud

router = APIRouter()


def get_db():
    """Dependency for database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/reminders", response_model=schemas.Reminder, status_code=status.HTTP_201_CREATED)
def create_reminder(
    reminder: schemas.ReminderCreate,
    db: Annotated[Session, Depends(get_db)]
):
    """
    Create a new reminder.
    
    - Validates phone number (E.164 format)
    - Validates scheduled time is in future
    - Converts local time to UTC for storage
    """
    try:
        db_reminder = crud.create_reminder(db, reminder)
        return db_reminder
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create reminder: {str(e)}"
        )


@router.get("/reminders", response_model=schemas.ReminderListResponse)
def list_reminders(
    db: Annotated[Session, Depends(get_db)],
    status: Annotated[models.ReminderStatus | None, Query()] = None,
    search: Annotated[str | None, Query()] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
    sort_by: Annotated[str, Query(pattern="^(scheduled_time|created_at|title)$")] = "scheduled_time",
    sort_order: Annotated[str, Query(pattern="^(asc|desc)$")] = "asc"
):
    """
    List reminders with filtering, searching, and sorting.
    
    - Filter by status (PENDING, COMPLETED, FAILED)
    - Search in title and message
    - Sort by scheduled_time, created_at, or title
    - Pagination support
    """
    reminders, total = crud.get_reminders(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    return schemas.ReminderListResponse(
        items=reminders,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/reminders/{reminder_id}", response_model=schemas.Reminder)
def get_reminder(
    reminder_id: int,
    db: Annotated[Session, Depends(get_db)]
):
    """Get a single reminder by ID."""
    db_reminder = crud.get_reminder(db, reminder_id)
    if not db_reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Reminder with id {reminder_id} not found"
        )
    return db_reminder


@router.put("/reminders/{reminder_id}", response_model=schemas.Reminder)
def update_reminder(
    reminder_id: int,
    reminder: schemas.ReminderUpdate,
    db: Annotated[Session, Depends(get_db)]
):
    """
    Update an existing reminder.
    
    - Handles timezone conversion if scheduled_time changes
    - Validates phone number if updated
    - Validates scheduled time is in future if updated
    """
    try:
        db_reminder = crud.update_reminder(db, reminder_id, reminder)
        if not db_reminder:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Reminder with id {reminder_id} not found"
            )
        return db_reminder
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update reminder: {str(e)}"
        )


@router.delete("/reminders/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder(
    reminder_id: int,
    db: Annotated[Session, Depends(get_db)]
):
    """Delete a reminder."""
    success = crud.delete_reminder(db, reminder_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Reminder with id {reminder_id} not found"
        )
    return None
