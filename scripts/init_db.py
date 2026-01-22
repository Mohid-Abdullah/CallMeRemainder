#!/usr/bin/env python3
"""
Script to initialize the database and create tables.
Run this script to create the .db file and set up the schema.
"""
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import Base, engine
from app.models import Reminder


def init_db():
    """Create all tables in the database."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully!")
    
    # Display table schema
    print("\n" + "="*50)
    print("Reminder Table Schema:")
    print("="*50)
    print(Reminder.__table__)
    print("\nColumns:")
    for column in Reminder.__table__.columns:
        print(f"  - {column.name}: {column.type} ({'nullable' if column.nullable else 'NOT NULL'})")
    
    print("\n" + "="*50)
    print("Database file location:", engine.url)
    print("="*50)


if __name__ == "__main__":
    init_db()
