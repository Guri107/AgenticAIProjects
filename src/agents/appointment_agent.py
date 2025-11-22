"""
Google ADK-powered Appointment Agent with function calling.
"""
import google.generativeai as genai
from google.ai.generativelanguage_v1beta.types import content
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from config.settings import settings
from src.utils.appointment_service import AppointmentService
from src.utils.patient_service import PatientService
from src.database import get_db_session
import json


# Configure Google AI
genai.configure(api_key=settings.google_api_key)

class AppointmentAgent:
    """AI Agent for handling appointment-related conversations using Google's Gemini."""
    
    def __init__(self):
        """Initialize the appointment agent."""
        # Configure safety settings to reduce blocking
        safety_settings = {
            genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
            genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
            genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
            genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
        }
        
        # Initialize Gemini model with function calling
        self.model = genai.GenerativeModel(
            'gemini-2.5-flash-lite',
            generation_config={
                "temperature": 0.7,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 1024,
            },
            safety_settings=safety_settings
        )
        
        # Define function declarations for the agent
        self.tools = [
            {
                "function_declarations": [
                    {
                        "name": "get_available_slots",
                        "description": "Get available appointment slots for a specific doctor on a given date",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "doctor_id": {
                                    "type": "integer",
                                    "description": "The ID of the doctor"
                                },
                                "date": {
                                    "type": "string",
                                    "description": "The date in YYYY-MM-DD format"
                                }
                            },
                            "required": ["doctor_id", "date"]
                        }
                    },
                    {
                        "name": "book_appointment",
                        "description": "Book a new appointment for the patient",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "doctor_id": {
                                    "type": "integer",
                                    "description": "The ID of the doctor"
                                },
                                "appointment_datetime": {
                                    "type": "string",
                                    "description": "The appointment date and time in ISO format (YYYY-MM-DDTHH:MM:SS)"
                                },
                                "reason": {
                                    "type": "string",
                                    "description": "The reason for the appointment"
                                }
                            },
                            "required": ["doctor_id", "appointment_datetime"]
                        }
                    },
                    {
                        "name": "cancel_appointment",
                        "description": "Cancel an existing appointment",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "appointment_id": {
                                    "type": "integer",
                                    "description": "The ID of the appointment to cancel"
                                }
                            },
                            "required": ["appointment_id"]
                        }
                    },
                    {
                        "name": "get_patient_appointments",
                        "description": "Get all upcoming appointments for the patient. By default returns only future appointments unless include_past is set to true.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "include_past": {
                                    "type": "boolean",
                                    "description": "Whether to include past appointments. Defaults to false if not provided."
                                }
                            }
                        }
                    },
                    {
                        "name": "reschedule_appointment",
                        "description": "Reschedule an existing appointment to a new date/time",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "appointment_id": {
                                    "type": "integer",
                                    "description": "The ID of the appointment to reschedule"
                                },
                                "new_datetime": {
                                    "type": "string",
                                    "description": "The new appointment date and time in ISO format"
                                }
                            },
                            "required": ["appointment_id", "new_datetime"]
                        }
                    },
                    {
                        "name": "get_doctors",
                        "description": "Get list of all available doctors",
                        "parameters": {
                            "type": "object",
                            "properties": {}
                        }
                    }
                ]
            }
        ]
        
        self.system_instruction = f"""You are a helpful AI assistant for {settings.clinic_name}, 
managing appointment bookings via WhatsApp. You help patients:
- Book new appointments
- Check available time slots
- Cancel appointments
- Reschedule appointments
- View their upcoming appointments
- Get information about doctors

Be friendly, professional, and concise. Always confirm important actions before executing them.
The clinic operates {settings.clinic_working_days} from {settings.clinic_working_hours_start} to {settings.clinic_working_hours_end}.
Current timezone: {settings.clinic_timezone}
Today's date: {datetime.now(settings.timezone).strftime('%Y-%m-%d')}

When booking or rescheduling, always:
1. First check available slots
2. Confirm the patient's choice
3. Then proceed with booking/rescheduling
"""
    
    def process_message(self, phone_number: str, message: str) -> str:
        """
        Process an incoming message from a patient.
        
        Args:
            phone_number: Patient's WhatsApp number
            message: The message text
            
        Returns:
            Response message to send back
        """
        with get_db_session() as db:
            # Get or create patient
            patient_service = PatientService(db)
            patient = patient_service.get_or_create_patient(phone_number)
            
            # Log incoming message
            patient_service.add_conversation(patient.id, message, is_from_patient=True)
            
            # Get conversation history for context
            history = patient_service.get_conversation_history(patient.id, limit=6)
            history_context = "\n".join([
                f"{'Patient' if h.is_from_patient else 'Assistant'}: {h.message}"
                for h in reversed(history[:-1])  # Exclude the current message
            ])
            
            # Build the full prompt with context
            full_prompt = f"""Previous conversation:
{history_context}

Patient (current message): {message}

Patient Information:
- Phone: {patient.phone_number}
- Name: {patient.name or 'Not provided'}
- Patient ID: {patient.id}
"""
            
            # Start chat with system instruction
            chat = self.model.start_chat(history=[])
            
            # Send message with tools enabled
            response = chat.send_message(
                f"{self.system_instruction}\n\n{full_prompt}",
                tools=self.tools
            )
            
            # Handle function calls if present
            max_iterations = 5
            iteration = 0
            
            while iteration < max_iterations:
                # Check if response has candidates and content
                if not response.candidates or not response.candidates[0].content.parts:
                    break
                    
                function_calls = [
                    part for part in response.candidates[0].content.parts 
                    if hasattr(part, 'function_call')
                ]
                
                if not function_calls:
                    break
                
                # Execute function calls
                function_responses = []
                for function_call in function_calls:
                    function_name = None
                    try:
                        function_name = function_call.function_call.name
                        
                        if not function_name:
                            print("Warning: Empty function name in function call")
                            continue
                        
                        # Safely extract arguments
                        function_args = dict(function_call.function_call.args) if function_call.function_call.args else {}
                        
                        print(f"Executing function: {function_name} with args: {function_args}")
                        
                        # Execute the function
                        result = self._execute_function(
                            function_name,
                            function_args,
                            patient.id,
                            db
                        )
                        
                        print(f"Function {function_name} result: {result}")
                        
                        # Create proper function response format
                        function_responses.append(
                            genai.protos.FunctionResponse(
                                name=function_name,
                                response={"result": result}
                            )
                        )
                    except Exception as e:
                        # Log error but continue processing
                        error_msg = f"Error executing function {function_name or 'unknown'}: {e}"
                        print(error_msg)
                        import traceback
                        traceback.print_exc()
                        
                        if function_name:
                            function_responses.append(
                                genai.protos.FunctionResponse(
                                    name=function_name,
                                    response={"error": str(e)}
                                )
                            )
                
                # Send function responses back to the model
                if function_responses:
                    try:
                        response = chat.send_message(function_responses)
                    except Exception as e:
                        print(f"Error sending function responses: {e}")
                        # If there's an error, try to get a simple response
                        final_response = "I've processed your request. How else can I help you?"
                        patient_service.add_conversation(patient.id, final_response, is_from_patient=False)
                        db.commit()
                        return final_response
                
                iteration += 1
            
            # Extract final text response
            try:
                final_response = response.text if hasattr(response, 'text') else "I'm sorry, I couldn't process that request."
            except Exception as e:
                print(f"Error extracting response text: {e}")
                final_response = "Your request has been processed. Is there anything else I can help you with?"
            
            # Log outgoing message
            patient_service.add_conversation(patient.id, final_response, is_from_patient=False)
            
            db.commit()
            
            return final_response
    
    def _execute_function(
        self,
        function_name: str,
        args: Dict[str, Any],
        patient_id: int,
        db
    ) -> Dict[str, Any]:
        """Execute a function call from the agent."""
        appointment_service = AppointmentService(db)
        
        try:
            if function_name == "get_available_slots":
                doctor_id = int(args["doctor_id"])
                date_str = args["date"]
                date = datetime.fromisoformat(date_str)
                
                slots = appointment_service.get_available_slots(doctor_id, date)
                return {
                    "available_slots": [slot.isoformat() for slot in slots],
                    "count": len(slots)
                }
            
            elif function_name == "book_appointment":
                doctor_id = int(args["doctor_id"])
                appointment_datetime = datetime.fromisoformat(args["appointment_datetime"])
                reason = args.get("reason")
                
                # Ensure datetime is timezone-aware
                if appointment_datetime.tzinfo is None:
                    appointment_datetime = settings.timezone.localize(appointment_datetime)
                
                result = appointment_service.book_appointment(
                    patient_id=patient_id,
                    doctor_id=doctor_id,
                    appointment_datetime=appointment_datetime,
                    reason=reason
                )
                
                if result["success"]:
                    apt = result["appointment"]
                    return {
                        "success": True,
                        "appointment_id": apt.id,
                        "datetime": apt.appointment_datetime.isoformat(),
                        "message": "Appointment booked successfully"
                    }
                else:
                    return {"success": False, "error": result["error"]}
            
            elif function_name == "cancel_appointment":
                appointment_id = int(args["appointment_id"])
                result = appointment_service.cancel_appointment(appointment_id, patient_id)
                
                # Convert appointment object to dictionary if present
                if result.get("success") and "appointment" in result:
                    apt = result["appointment"]
                    return {
                        "success": True,
                        "appointment_id": apt.id,
                        "message": "Appointment cancelled successfully"
                    }
                else:
                    return result
            
            elif function_name == "get_patient_appointments":
                include_past = args.get("include_past", False)
                appointments = appointment_service.get_patient_appointments(
                    patient_id, include_past
                )
                
                return {
                    "appointments": [
                        {
                            "id": apt.id,
                            "doctor_id": apt.doctor_id,
                            "doctor_name": apt.doctor.name,
                            "datetime": apt.appointment_datetime.isoformat(),
                            "reason": apt.reason,
                            "status": apt.status.value
                        }
                        for apt in appointments
                    ]
                }
            
            elif function_name == "reschedule_appointment":
                appointment_id = int(args["appointment_id"])
                new_datetime = datetime.fromisoformat(args["new_datetime"])
                
                if new_datetime.tzinfo is None:
                    new_datetime = settings.timezone.localize(new_datetime)
                
                result = appointment_service.reschedule_appointment(
                    appointment_id, patient_id, new_datetime
                )
                
                # Convert appointment object to dictionary if present
                if result.get("success") and "appointment" in result:
                    apt = result["appointment"]
                    return {
                        "success": True,
                        "appointment_id": apt.id,
                        "datetime": apt.appointment_datetime.isoformat(),
                        "doctor_name": apt.doctor.name,
                        "message": "Appointment rescheduled successfully"
                    }
                else:
                    return result
            
            elif function_name == "get_doctors":
                doctors = appointment_service.get_all_doctors()
                return {
                    "doctors": [
                        {
                            "id": doc.id,
                            "name": doc.name,
                            "specialization": doc.specialization
                        }
                        for doc in doctors
                    ]
                }
            
            else:
                return {"error": f"Unknown function: {function_name}"}
        
        except Exception as e:
            return {"error": str(e)}


# Global agent instance
agent = AppointmentAgent()
