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
        # #region agent log
        with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"E","location":"worker.py:21","message":"check_and_process_due_reminders start","data":{{"due_count":len(due_reminders)}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
        # #endregion
        
        if not due_reminders:
            logger.debug("No due reminders found")
            return
        
        logger.info(f"Found {len(due_reminders)} due reminder(s) to process")
        
        for reminder in due_reminders:
            try:
                logger.info(f"Processing reminder {reminder.id}: {reminder.title}")
                # #region agent log
                with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"E","location":"worker.py:31","message":"Processing reminder","data":{{"reminder_id":reminder.id,"phone":reminder.phone_number,"vapi_client_is_none":vapi_client is None}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
                # #endregion
                
                # Check if Vapi client is available
                if vapi_client is None:
                    logger.error("Vapi client is not initialized. Check VAPI_API_KEY configuration.")
                    # #region agent log
                    with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"A,B","location":"worker.py:36","message":"vapi_client is None","data":{{"reminder_id":reminder.id}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
                    # #endregion
                    crud.update_reminder_status(db, reminder.id, models.ReminderStatus.FAILED)
                    continue
                
                # Make the call using Vapi
                result = vapi_client.make_call(
                    phone_number=reminder.phone_number,
                    message=reminder.message
                )
                # #region agent log
                with open('/Users/mac/CallMeRemainder/.cursor/debug.log', 'a') as f: f.write(f'{{"sessionId":"debug-session","runId":"run1","hypothesisId":"C,D","location":"worker.py:43","message":"make_call result","data":{{"reminder_id":reminder.id,"success":result.get("success"),"call_id":result.get("call_id"),"error":result.get("error")}},"timestamp":{int(__import__("time").time()*1000)}}}\n')
                # #endregion
                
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
