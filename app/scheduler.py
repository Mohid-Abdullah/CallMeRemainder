"""
APScheduler setup for periodic background worker.
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.config import settings
from app.worker import check_and_process_due_reminders

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def start_scheduler():
    """Start the scheduler with periodic reminder checking."""
    if scheduler.running:
        logger.warning("Scheduler is already running")
        return
    
    # Schedule the worker to run periodically
    interval_seconds = settings.worker_check_interval_seconds
    scheduler.add_job(
        check_and_process_due_reminders,
        trigger=IntervalTrigger(seconds=interval_seconds),
        id="check_due_reminders",
        replace_existing=True,
        max_instances=1  # Prevent overlapping runs
    )
    
    scheduler.start()
    logger.info(f"Scheduler started. Checking for due reminders every {interval_seconds} seconds")


def shutdown_scheduler():
    """Shutdown the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=True)
        logger.info("Scheduler shut down")
