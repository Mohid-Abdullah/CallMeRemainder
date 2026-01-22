#!/usr/bin/env python3
"""
Script to view the database schema without creating tables.
"""
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models import Reminder, ReminderStatus


def view_schema():
    """Display the Reminder table schema."""
    print("="*60)
    print("Reminder Table Schema")
    print("="*60)
    print(f"\nTable Name: {Reminder.__tablename__}")
    print("\nColumns:")
    print("-" * 60)
    for column in Reminder.__table__.columns:
        nullable = "NULL" if column.nullable else "NOT NULL"
        default = f" DEFAULT {column.default.arg}" if column.default else ""
        print(f"  {column.name:20} {str(column.type):25} {nullable}{default}")
    
    print("\n" + "="*60)
    print("Status Enum Values:")
    print("-" * 60)
    for status in ReminderStatus:
        print(f"  - {status.name}: {status.value}")
    print("="*60)


if __name__ == "__main__":
    view_schema()
