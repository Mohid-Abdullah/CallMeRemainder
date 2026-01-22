from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from app import models, schemas
from app.utils import convert_to_utc, format_phone_number, is_future_time, validate_phone_number


def get_reminder(db: Session, reminder_id: int):
    """Get a reminder by ID."""
    return db.query(models.Reminder).filter(models.Reminder.id == reminder_id).first()


def get_reminders(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: models.ReminderStatus | None = None,
    search: str | None = None,
    sort_by: str = "scheduled_time",
    sort_order: str = "asc"
):
    """
    Get reminders with filtering, searching, and sorting.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        status: Filter by status
        search: Search in title and message (case-insensitive)
        sort_by: Field to sort by (scheduled_time, created_at, title)
        sort_order: Sort order (asc, desc)
        
    Returns:
        Tuple of (list of reminders, total count)
    """
    query = db.query(models.Reminder)
    
    # Filter by status
    if status:
        query = query.filter(models.Reminder.status == status)
    
    # Search in title and message
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                models.Reminder.title.ilike(search_pattern),
                models.Reminder.message.ilike(search_pattern)
            )
        )
    
    # Get total count before pagination
    total = query.count()
    
    # Sort
    sort_column = getattr(models.Reminder, sort_by, models.Reminder.scheduled_time)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    # Paginate
    reminders = query.offset(skip).limit(limit).all()
    
    return reminders, total


def get_due_reminders(db: Session):
    """
    Get reminders that are due (scheduled_time <= now() and status = PENDING).
    
    Args:
        db: Database session
        
    Returns:
        List of due reminders
    """
    now = datetime.utcnow()
    return db.query(models.Reminder).filter(
        models.Reminder.scheduled_time <= now,
        models.Reminder.status == models.ReminderStatus.PENDING
    ).all()


def create_reminder(db: Session, reminder: schemas.ReminderCreate):
    """
    Create a new reminder.
    Converts local scheduled_time to UTC using timezone.
    Validates that the UTC time is in the future.
    """
    reminder_data = reminder.model_dump()
    
    # Convert local time to UTC
    local_time = reminder_data["scheduled_time"]
    timezone_str = reminder_data["timezone"]
    utc_time = convert_to_utc(local_time, timezone_str)
    
    # Validate UTC time is in the future
    if not is_future_time(utc_time):
        raise ValueError("Scheduled time must be in the future")
    
    reminder_data["scheduled_time"] = utc_time
    
    # Format phone number to E.164
    reminder_data["phone_number"] = format_phone_number(reminder_data["phone_number"])
    
    db_reminder = models.Reminder(**reminder_data)
    db.add(db_reminder)
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def update_reminder(db: Session, reminder_id: int, reminder: schemas.ReminderUpdate):
    """
    Update an existing reminder.
    Handles timezone conversion if scheduled_time changes.
    """
    db_reminder = get_reminder(db, reminder_id)
    if not db_reminder:
        return None
    
    update_data = reminder.model_dump(exclude_unset=True)
    
    # Handle timezone conversion if scheduled_time is being updated
    if "scheduled_time" in update_data:
        local_time = update_data["scheduled_time"]
        # Use new timezone if provided, otherwise use existing
        timezone_str = update_data.get("timezone", db_reminder.timezone)
        utc_time = convert_to_utc(local_time, timezone_str)
        
        # Validate UTC time is in the future
        if not is_future_time(utc_time):
            raise ValueError("Scheduled time must be in the future")
        
        update_data["scheduled_time"] = utc_time
    
    # Format phone number if updated
    if "phone_number" in update_data:
        update_data["phone_number"] = format_phone_number(update_data["phone_number"])
    
    for field, value in update_data.items():
        setattr(db_reminder, field, value)
    
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def update_reminder_status(
    db: Session,
    reminder_id: int,
    status: models.ReminderStatus
):
    """
    Update reminder status.
    
    Args:
        db: Database session
        reminder_id: Reminder ID
        status: New status
        
    Returns:
        Updated reminder or None if not found
    """
    db_reminder = get_reminder(db, reminder_id)
    if not db_reminder:
        return None
    
    db_reminder.status = status
    db.commit()
    db.refresh(db_reminder)
    return db_reminder


def delete_reminder(db: Session, reminder_id: int):
    """Delete a reminder."""
    db_reminder = get_reminder(db, reminder_id)
    if not db_reminder:
        return False
    
    db.delete(db_reminder)
    db.commit()
    return True
