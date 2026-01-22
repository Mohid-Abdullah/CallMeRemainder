"""
Utility functions for phone validation, timezone conversion, and time validation.
"""
import phonenumbers
from datetime import datetime
from pytz import timezone, UTC
from typing import Optional


def validate_phone_number(phone: str) -> bool:
    """
    Validate phone number in E.164 format.
    
    Args:
        phone: Phone number string
        
    Returns:
        True if valid E.164 format, False otherwise
    """
    try:
        # Parse the phone number
        parsed = phonenumbers.parse(phone, None)
        # Check if it's a valid number and in E.164 format
        return phonenumbers.is_valid_number(parsed) and phonenumbers.is_possible_number(parsed)
    except (phonenumbers.NumberParseException, Exception):
        return False


def format_phone_number(phone: str) -> str:
    """
    Normalize phone number to E.164 format.
    
    Args:
        phone: Phone number string
        
    Returns:
        E.164 formatted phone number
    """
    try:
        parsed = phonenumbers.parse(phone, None)
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except (phonenumbers.NumberParseException, Exception):
        return phone  # Return original if parsing fails


def convert_to_utc(local_time: datetime, timezone_str: str) -> datetime:
    """
    Convert local time to UTC.
    
    Args:
        local_time: Local datetime (naive)
        timezone_str: Timezone string (e.g., 'America/New_York', 'UTC')
        
    Returns:
        UTC datetime (naive)
    """
    try:
        # Get timezone object
        tz = timezone(timezone_str)
        # Localize the naive datetime
        local_dt = tz.localize(local_time)
        # Convert to UTC
        utc_dt = local_dt.astimezone(UTC)
        # Return as naive UTC datetime
        return utc_dt.replace(tzinfo=None)
    except Exception:
        # If timezone conversion fails, assume it's already UTC
        return local_time


def is_future_time(dt: datetime) -> bool:
    """
    Validate that datetime is in the future.
    
    Args:
        dt: Datetime to validate
        
    Returns:
        True if datetime is in the future, False otherwise
    """
    return dt > datetime.utcnow()
