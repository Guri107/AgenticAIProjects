"""
WhatsApp integration using Twilio.
"""
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
from config.settings import settings
from typing import Optional
import structlog

logger = structlog.get_logger()


class WhatsAppClient:
    """Client for sending and receiving WhatsApp messages via Twilio."""
    
    def __init__(self):
        """Initialize Twilio client."""
        self.client = Client(
            settings.twilio_account_sid,
            settings.twilio_auth_token
        )
        self.from_number = settings.twilio_whatsapp_number
    
    def send_message(self, to_number: str, message: str) -> bool:
        """
        Send a WhatsApp message to a phone number.
        
        Args:
            to_number: Recipient's phone number (with country code)
            message: Message text to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Ensure number has whatsapp: prefix
            if not to_number.startswith('whatsapp:'):
                to_number = f'whatsapp:{to_number}'
            
            message_obj = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )
            
            logger.info(
                "WhatsApp message sent",
                to=to_number,
                message_sid=message_obj.sid,
                status=message_obj.status
            )
            
            return True
        
        except Exception as e:
            logger.error(
                "Failed to send WhatsApp message",
                to=to_number,
                error=str(e)
            )
            return False
    
    def send_appointment_confirmation(
        self,
        to_number: str,
        patient_name: str,
        doctor_name: str,
        appointment_datetime: str,
        clinic_name: Optional[str] = None
    ) -> bool:
        """Send appointment confirmation message."""
        if clinic_name is None:
            clinic_name = settings.clinic_name
        
        message = f"""✅ Appointment Confirmed!

Hello {patient_name},

Your appointment has been scheduled:
🏥 Clinic: {clinic_name}
👨‍⚕️ Doctor: {doctor_name}
📅 Date & Time: {appointment_datetime}

We look forward to seeing you!

To cancel or reschedule, simply reply to this message.
"""
        return self.send_message(to_number, message)
    
    def send_appointment_reminder(
        self,
        to_number: str,
        patient_name: str,
        doctor_name: str,
        appointment_datetime: str
    ) -> bool:
        """Send appointment reminder message."""
        message = f"""🔔 Appointment Reminder

Hello {patient_name},

This is a reminder of your upcoming appointment:
👨‍⚕️ Doctor: {doctor_name}
📅 Date & Time: {appointment_datetime}

Please reply 'CONFIRM' to confirm your attendance or 'RESCHEDULE' if you need to change the time.

See you soon!
"""
        return self.send_message(to_number, message)
    
    def send_cancellation_confirmation(
        self,
        to_number: str,
        patient_name: str,
        appointment_datetime: str
    ) -> bool:
        """Send appointment cancellation confirmation."""
        message = f"""❌ Appointment Cancelled

Hello {patient_name},

Your appointment scheduled for {appointment_datetime} has been cancelled.

If you'd like to book a new appointment, just send us a message!

Thank you.
"""
        return self.send_message(to_number, message)
    
    @staticmethod
    def create_response(message: str) -> str:
        """
        Create a TwiML response for webhook.
        
        Args:
            message: Response message text
            
        Returns:
            TwiML XML string
        """
        response = MessagingResponse()
        response.message(message)
        return str(response)


# Global WhatsApp client instance
whatsapp_client = WhatsAppClient()
