"""
Patient service for managing patient records.
"""
from typing import Optional
from sqlalchemy.orm import Session
from src.database import Patient, ConversationHistory


class PatientService:
    """Service for managing patient records."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_or_create_patient(self, phone_number: str, name: Optional[str] = None) -> Patient:
        """
        Get existing patient or create new one by phone number.
        
        Args:
            phone_number: Patient's WhatsApp phone number
            name: Patient's name (optional)
            
        Returns:
            Patient object
        """
        # Clean phone number (remove whatsapp: prefix if present)
        phone_number = phone_number.replace('whatsapp:', '').strip()
        
        patient = self.db.query(Patient).filter(
            Patient.phone_number == phone_number
        ).first()
        
        if not patient:
            patient = Patient(
                phone_number=phone_number,
                name=name
            )
            self.db.add(patient)
            self.db.commit()
            self.db.refresh(patient)
        elif name and not patient.name:
            # Update patient name if it was not set before
            patient.name = name
            self.db.commit()
        
        return patient
    
    def update_patient(
        self,
        patient_id: int,
        name: Optional[str] = None,
        email: Optional[str] = None,
        date_of_birth: Optional[str] = None
    ) -> Patient:
        """Update patient information."""
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        
        if not patient:
            raise ValueError(f"Patient with ID {patient_id} not found")
        
        if name:
            patient.name = name
        if email:
            patient.email = email
        if date_of_birth:
            from datetime import datetime
            patient.date_of_birth = datetime.fromisoformat(date_of_birth)
        
        self.db.commit()
        self.db.refresh(patient)
        return patient
    
    def add_conversation(self, patient_id: int, message: str, is_from_patient: bool = True):
        """Add a conversation entry to history."""
        conversation = ConversationHistory(
            patient_id=patient_id,
            message=message,
            is_from_patient=is_from_patient
        )
        self.db.add(conversation)
        self.db.commit()
    
    def get_conversation_history(self, patient_id: int, limit: int = 10):
        """Get recent conversation history for a patient."""
        return self.db.query(ConversationHistory).filter(
            ConversationHistory.patient_id == patient_id
        ).order_by(ConversationHistory.timestamp.desc()).limit(limit).all()
