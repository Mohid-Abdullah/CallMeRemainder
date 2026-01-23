"""
Background worker for processing due reminders and triggering Vapi calls.
"""
import logging
from datetime import datetime

from app.database import SessionLocal
from app import models, crud
from app.vapi import trigger_outbound_call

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

        logger.info("Found %s due reminder(s) to process", len(due_reminders))

        for reminder in due_reminders:
            try:
                logger.info(
                    "Processing reminder %s: %s",
                    reminder.id,
                    reminder.title,
                )

                # Trigger Vapi outbound call
                result = trigger_outbound_call(
                    phone_number=reminder.phone_number,
                    message=reminder.message,
                    reminder_id=reminder.id,
                )

                # Update reminder status based on result
                if result.get("success"):
                    crud.update_reminder_status(
                        db, reminder.id, models.ReminderStatus.COMPLETED
                    )
                    logger.info(
                        "Reminder %s completed successfully. Call ID: %s",
                        reminder.id,
                        result.get("call_id"),
                    )
                else:
                    crud.update_reminder_status(
                        db, reminder.id, models.ReminderStatus.FAILED
                    )
                    error = result.get("error", "Unknown error")
                    logger.error("Reminder %s failed: %s", reminder.id, error)

            except Exception as e:
                # Mark as failed if exception occurs
                logger.error(
                    "Exception processing reminder %s: %s",
                    reminder.id,
                    e,
                    exc_info=True,
                )
                try:
                    crud.update_reminder_status(
                        db, reminder.id, models.ReminderStatus.FAILED
                    )
                except Exception as db_error:
                    logger.error(
                        "Failed to update reminder %s status: %s",
                        reminder.id,
                        db_error,
                    )

    except Exception as e:
        logger.error(
            "Error in check_and_process_due_reminders: %s", e, exc_info=True
        )
    finally:
        db.close()
