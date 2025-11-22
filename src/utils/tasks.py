"""
Celery tasks for background jobs like sending reminders.
"""
from celery import Celery
from datetime import datetime, timedelta
from config.settings import settings
from src.database import get_db_session, Appointment, AppointmentStatus
from src.whatsapp.client import whatsapp_client
import structlog

logger = structlog.get_logger()

# Initialize Celery
celery_app = Celery(
    'appointment_tasks',
    broker=settings.redis_url,
    backend=settings.redis_url
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone=settings.clinic_timezone,
    enable_utc=True,
)


@celery_app.task(name='send_appointment_reminders')
def send_appointment_reminders():
    """
    Send reminders for upcoming appointments.
    
    This task should be scheduled to run periodically (e.g., hourly).
    """
    if not settings.send_reminders:
        logger.info("Reminders disabled in settings")
        return
    
    with get_db_session() as db:
        # Calculate the reminder window
        now = datetime.now(settings.timezone)
        reminder_time = now + timedelta(hours=settings.reminder_hours_before)
        window_start = reminder_time - timedelta(minutes=30)
        window_end = reminder_time + timedelta(minutes=30)
        
        # Find appointments that need reminders
        appointments = db.query(Appointment).filter(
            Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED]),
            Appointment.reminder_sent == False,
            Appointment.appointment_datetime >= window_start,
            Appointment.appointment_datetime <= window_end
        ).all()
        
        logger.info(
            "Processing appointment reminders",
            count=len(appointments),
            window_start=window_start.isoformat(),
            window_end=window_end.isoformat()
        )
        
        sent_count = 0
        for appointment in appointments:
            try:
                # Format appointment datetime
                apt_time = appointment.appointment_datetime.strftime('%A, %B %d, %Y at %I:%M %p')
                
                # Send reminder
                success = whatsapp_client.send_appointment_reminder(
                    to_number=appointment.patient.phone_number,
                    patient_name=appointment.patient.name or "Patient",
                    doctor_name=appointment.doctor.name,
                    appointment_datetime=apt_time
                )
                
                if success:
                    appointment.reminder_sent = True
                    sent_count += 1
                    logger.info(
                        "Reminder sent",
                        appointment_id=appointment.id,
                        patient_phone=appointment.patient.phone_number
                    )
            
            except Exception as e:
                logger.error(
                    "Failed to send reminder",
                    appointment_id=appointment.id,
                    error=str(e)
                )
        
        db.commit()
        
        logger.info(
            "Reminder task completed",
            sent=sent_count,
            total=len(appointments)
        )
        
        return {
            'sent': sent_count,
            'total': len(appointments)
        }


@celery_app.task(name='cleanup_old_conversations')
def cleanup_old_conversations(days_to_keep: int = 90):
    """
    Clean up old conversation history.
    
    Args:
        days_to_keep: Number of days of conversation history to keep
    """
    with get_db_session() as db:
        from src.database import ConversationHistory
        
        cutoff_date = datetime.now(settings.timezone) - timedelta(days=days_to_keep)
        
        deleted = db.query(ConversationHistory).filter(
            ConversationHistory.timestamp < cutoff_date
        ).delete()
        
        db.commit()
        
        logger.info(
            "Cleaned up old conversations",
            deleted_count=deleted,
            cutoff_date=cutoff_date.isoformat()
        )
        
        return {'deleted': deleted}


# Configure periodic tasks
celery_app.conf.beat_schedule = {
    'send-reminders-hourly': {
        'task': 'send_appointment_reminders',
        'schedule': 3600.0,  # Every hour
    },
    'cleanup-conversations-weekly': {
        'task': 'cleanup_old_conversations',
        'schedule': 604800.0,  # Every week
        'kwargs': {'days_to_keep': 90}
    },
}
