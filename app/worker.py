"""
Background worker for processing due reminders and triggering Vapi calls.
"""
import logging
from datetime import datetime
from app.database import SessionLocal
from app import models, crud
from app.vapi import vapi_client

logger = logging.getLogger(__name__)


def check_and_process_due_reminders():
    """
    Check for due reminders and process them by making Vapi calls.
    This function is called periodically by the scheduler.
    """
    db = SessionLocal()
    try:
        # Get all due reminders
        due_reminders = crud.get_due_reminders(db)
        
        if not due_reminders:
            logger.debug("No due reminders found")
            return
        
        logger.info(f"Found {len(due_reminders)} due reminder(s) to process")
        
        for reminder in due_reminders:
            try:
                logger.info(f"Processing reminder {reminder.id}: {reminder.title}")
                
                # Make the call using Vapi
                result = vapi_client.make_call(
                    phone_number=reminder.phone_number,
                    message=reminder.message
                )
                
                # Update reminder status based on result
                if result.get("success"):
                    crud.update_reminder_status(db, reminder.id, models.ReminderStatus.COMPLETED)
                    logger.info(f"Reminder {reminder.id} completed successfully. Call ID: {result.get('call_id')}")
                else:
                    crud.update_reminder_status(db, reminder.id, models.ReminderStatus.FAILED)
                    error = result.get("error", "Unknown error")
                    logger.error(f"Reminder {reminder.id} failed: {error}")
                    
            except Exception as e:
                # Mark as failed if exception occurs
                logger.error(f"Exception processing reminder {reminder.id}: {str(e)}", exc_info=True)
                try:
                    crud.update_reminder_status(db, reminder.id, models.ReminderStatus.FAILED)
                except Exception as db_error:
                    logger.error(f"Failed to update reminder {reminder.id} status: {str(db_error)}")
        
    except Exception as e:
        logger.error(f"Error in check_and_process_due_reminders: {str(e)}", exc_info=True)
    finally:
        db.close()
