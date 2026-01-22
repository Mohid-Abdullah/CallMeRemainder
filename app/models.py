import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum

from app.database import Base


class ReminderStatus(enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    message = Column(String, nullable=False)
    phone_number = Column(String, nullable=False, index=True)
    scheduled_time = Column(DateTime, nullable=False, index=True)
    timezone = Column(String, nullable=False)
    status = Column(Enum(ReminderStatus), default=ReminderStatus.PENDING, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
