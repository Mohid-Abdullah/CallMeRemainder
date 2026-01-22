from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator, Field
from app.models import ReminderStatus
from app.utils import validate_phone_number, is_future_time


class ReminderBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1)
    phone_number: str
    scheduled_time: datetime
    timezone: str
    
    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Validate phone number is in E.164 format."""
        if not validate_phone_number(v):
            raise ValueError("Phone number must be in valid E.164 format (e.g., +14155552671)")
        return v
    
    @field_validator("scheduled_time")
    @classmethod
    def validate_future_time(cls, v: datetime) -> datetime:
        """
        Basic validation that scheduled time is not too far in the past.
        Final validation with timezone conversion happens in CRUD layer.
        """
        # Basic check - allow some flexibility since we'll validate after UTC conversion
        # This prevents obviously invalid times (more than 1 day in the past)
        from datetime import timedelta
        # Use UTC now for comparison to avoid timezone issues
        now = datetime.utcnow()
        # Make v naive if it's timezone-aware
        if v.tzinfo is not None:
            v = v.replace(tzinfo=None)
        if v < now - timedelta(days=1):
            raise ValueError("Scheduled time appears to be too far in the past")
        return v
    
    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        """Basic timezone validation."""
        try:
            from pytz import timezone as tz
            tz(v)  # Try to create timezone object
            return v
        except Exception:
            raise ValueError(f"Invalid timezone: {v}")


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    message: Optional[str] = Field(None, min_length=1)
    phone_number: Optional[str] = None
    scheduled_time: Optional[datetime] = None
    timezone: Optional[str] = None
    status: Optional[ReminderStatus] = None
    
    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate phone number if provided."""
        if v is not None and not validate_phone_number(v):
            raise ValueError("Phone number must be in valid E.164 format (e.g., +14155552671)")
        return v
    
    @field_validator("scheduled_time")
    @classmethod
    def validate_future_time(cls, v: Optional[datetime]) -> Optional[datetime]:
        """
        Basic validation if scheduled time is provided.
        Final validation with timezone conversion happens in CRUD layer.
        """
        if v is not None:
            # Basic check - allow some flexibility since we'll validate after UTC conversion
            from datetime import timedelta
            # Use UTC now for comparison to avoid timezone issues
            now = datetime.utcnow()
            # Make v naive if it's timezone-aware
            if v.tzinfo is not None:
                v = v.replace(tzinfo=None)
            if v < now - timedelta(days=1):
                raise ValueError("Scheduled time appears to be too far in the past")
        return v
    
    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: Optional[str]) -> Optional[str]:
        """Basic timezone validation if provided."""
        if v is not None:
            try:
                from pytz import timezone as tz
                tz(v)  # Try to create timezone object
            except Exception:
                raise ValueError(f"Invalid timezone: {v}")
        return v


class Reminder(ReminderBase):
    id: int
    status: ReminderStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReminderListQuery(BaseModel):
    """Query parameters for listing reminders."""
    status: Optional[ReminderStatus] = None
    search: Optional[str] = None
    skip: int = Field(0, ge=0)
    limit: int = Field(100, ge=1, le=1000)
    sort_by: str = Field("scheduled_time", pattern="^(scheduled_time|created_at|title)$")
    sort_order: str = Field("asc", pattern="^(asc|desc)$")


class ReminderListResponse(BaseModel):
    """Response for listing reminders with pagination."""
    items: list[Reminder]
    total: int
    skip: int
    limit: int

    class Config:
        from_attributes = True

