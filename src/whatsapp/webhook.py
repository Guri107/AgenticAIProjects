"""
Flask webhook handler for WhatsApp messages.
"""
from flask import Flask, request, Response
from src.agents import agent
from src.whatsapp.client import whatsapp_client
from config.settings import settings
import structlog

logger = structlog.get_logger()

app = Flask(__name__)
app.config['SECRET_KEY'] = settings.secret_key


@app.route('/webhook/whatsapp', methods=['POST'])
def whatsapp_webhook():
    """
    Webhook endpoint for receiving WhatsApp messages from Twilio.
    
    Twilio sends POST requests here when messages are received.
    """
    try:
        # Get message details from Twilio request
        incoming_msg = request.values.get('Body', '').strip()
        from_number = request.values.get('From', '')
        
        logger.info(
            "Received WhatsApp message",
            from_number=from_number,
            message=incoming_msg
        )
        
        if not incoming_msg or not from_number:
            logger.warning("Empty message or missing phone number")
            return Response(
                whatsapp_client.create_response("Sorry, I didn't receive your message. Please try again."),
                mimetype='application/xml'
            )
        
        # Process message with AI agent
        response_message = agent.process_message(from_number, incoming_msg)
        
        logger.info(
            "Sending response",
            to_number=from_number,
            response=response_message
        )
        
        # Return TwiML response
        return Response(
            whatsapp_client.create_response(response_message),
            mimetype='application/xml'
        )
    
    except Exception as e:
        logger.error(
            "Error processing WhatsApp message",
            error=str(e),
            exc_info=True
        )
        
        # Return error response
        return Response(
            whatsapp_client.create_response(
                "I apologize, but I encountered an error processing your request. Please try again later."
            ),
            mimetype='application/xml'
        )


@app.route('/webhook/whatsapp/status', methods=['POST'])
def whatsapp_status():
    """
    Webhook endpoint for receiving message status updates from Twilio.
    """
    message_sid = request.values.get('MessageSid')
    message_status = request.values.get('MessageStatus')
    
    logger.info(
        "Message status update",
        message_sid=message_sid,
        status=message_status
    )
    
    return Response('OK', status=200)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return {'status': 'healthy', 'service': 'whatsapp-appointment-assistant'}, 200


@app.route('/', methods=['GET'])
def index():
    """Root endpoint."""
    return {
        'service': 'WhatsApp Appointment Assistant',
        'clinic': settings.clinic_name,
        'status': 'running'
    }, 200


if __name__ == '__main__':
    # Initialize database
    from src.database import init_db
    init_db()
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=(settings.flask_env == 'development')
    )
