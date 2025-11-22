"""
Appointment management service with business logic.
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from config.settings import settings
from src.database import Appointment, Doctor, Patient, AppointmentStatus
import pytz


class AppointmentService:
    """Service for managing appointments with business logic."""
    
    def __init__(self, db: Session):
        self.db = db
        self.timezone = settings.timezone
    
    def get_available_slots(
        self,
        doctor_id: int,
        date: datetime,
        duration_minutes: Optional[int] = None
    ) -> List[datetime]:
        """
        Get available time slots for a doctor on a specific date.
        
        Args:
            doctor_id: Doctor's ID
            date: Date to check availability
            duration_minutes: Appointment duration (default from settings)
            
        Returns:
            List of available datetime slots
        """
        if duration_minutes is None:
            duration_minutes = settings.appointment_duration_minutes
        
        # Check if date is a working day
        if date.strftime('%A') not in settings.working_days_list:
            return []
        
        # Parse working hours
        start_hour, start_minute = map(int, settings.clinic_working_hours_start.split(':'))
        end_hour, end_minute = map(int, settings.clinic_working_hours_end.split(':'))
        
        # Generate all possible slots
        day_start = self.timezone.localize(
            datetime(date.year, date.month, date.day, start_hour, start_minute)
        )
        day_end = self.timezone.localize(
            datetime(date.year, date.month, date.day, end_hour, end_minute)
        )
        
        all_slots = []
        current_slot = day_start
        while current_slot + timedelta(minutes=duration_minutes) <= day_end:
            all_slots.append(current_slot)
            current_slot += timedelta(minutes=duration_minutes)
        
        # Get existing appointments for the doctor on this date
        existing_appointments = self.db.query(Appointment).filter(
            and_(
                Appointment.doctor_id == doctor_id,
                Appointment.appointment_datetime >= day_start,
                Appointment.appointment_datetime < day_end,
                Appointment.status.in_([
                    AppointmentStatus.PENDING,
                    AppointmentStatus.CONFIRMED
                ])
            )
        ).all()
        
        # Remove occupied slots
        occupied_times = set()
        for apt in existing_appointments:
            apt_end = apt.appointment_datetime + timedelta(minutes=apt.duration_minutes)
            current = apt.appointment_datetime
            while current < apt_end:
                occupied_times.add(current)
                current += timedelta(minutes=duration_minutes)
        
        available_slots = [slot for slot in all_slots if slot not in occupied_times]
        
        # Filter out past slots
        now = datetime.now(self.timezone)
        minimum_booking_time = now + timedelta(hours=settings.booking_minimum_hours)
        available_slots = [slot for slot in available_slots if slot >= minimum_booking_time]
        
        return available_slots
    
    def book_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        appointment_datetime: datetime,
        reason: Optional[str] = None,
        duration_minutes: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Book a new appointment.
        
        Args:
            patient_id: Patient's ID
            doctor_id: Doctor's ID
            appointment_datetime: Desired appointment time
            reason: Reason for appointment
            duration_minutes: Duration in minutes
            
        Returns:
            Dict with status and appointment or error message
        """
        if duration_minutes is None:
            duration_minutes = settings.appointment_duration_minutes
        
        # Validate appointment is in the future
        now = datetime.now(self.timezone)
        minimum_booking_time = now + timedelta(hours=settings.booking_minimum_hours)
        
        if appointment_datetime < minimum_booking_time:
            return {
                "success": False,
                "error": f"Appointments must be booked at least {settings.booking_minimum_hours} hours in advance"
            }
        
        # Validate appointment is within booking window
        max_advance_date = now + timedelta(days=settings.booking_advance_days)
        if appointment_datetime > max_advance_date:
            return {
                "success": False,
                "error": f"Cannot book appointments more than {settings.booking_advance_days} days in advance"
            }
        
        # Check if slot is available
        available_slots = self.get_available_slots(doctor_id, appointment_datetime, duration_minutes)
        
        if appointment_datetime not in available_slots:
            return {
                "success": False,
                "error": "This time slot is not available"
            }
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_datetime=appointment_datetime,
            duration_minutes=duration_minutes,
            reason=reason,
            status=AppointmentStatus.CONFIRMED
        )
        
        self.db.add(appointment)
        self.db.commit()
        self.db.refresh(appointment)
        
        return {
            "success": True,
            "appointment": appointment
        }
    
    def cancel_appointment(self, appointment_id: int, patient_id: int) -> Dict[str, Any]:
        """Cancel an appointment."""
        appointment = self.db.query(Appointment).filter(
            and_(
                Appointment.id == appointment_id,
                Appointment.patient_id == patient_id
            )
        ).first()
        
        if not appointment:
            return {"success": False, "error": "Appointment not found"}
        
        if appointment.status == AppointmentStatus.CANCELLED:
            return {"success": False, "error": "Appointment already cancelled"}
        
        if appointment.status == AppointmentStatus.COMPLETED:
            return {"success": False, "error": "Cannot cancel completed appointment"}
        
        appointment.status = AppointmentStatus.CANCELLED
        self.db.commit()
        
        return {"success": True, "appointment": appointment}
    
    def get_patient_appointments(
        self,
        patient_id: int,
        include_past: bool = False
    ) -> List[Appointment]:
        """Get all appointments for a patient."""
        query = self.db.query(Appointment).filter(Appointment.patient_id == patient_id)
        
        if not include_past:
            now = datetime.now(self.timezone)
            query = query.filter(Appointment.appointment_datetime >= now)
        
        return query.order_by(Appointment.appointment_datetime).all()
    
    def reschedule_appointment(
        self,
        appointment_id: int,
        patient_id: int,
        new_datetime: datetime
    ) -> Dict[str, Any]:
        """Reschedule an existing appointment."""
        appointment = self.db.query(Appointment).filter(
            and_(
                Appointment.id == appointment_id,
                Appointment.patient_id == patient_id
            )
        ).first()
        
        if not appointment:
            return {"success": False, "error": "Appointment not found"}
        
        if appointment.status in [AppointmentStatus.CANCELLED, AppointmentStatus.COMPLETED]:
            return {"success": False, "error": f"Cannot reschedule {appointment.status.value} appointment"}
        
        # Check if new slot is available
        available_slots = self.get_available_slots(
            appointment.doctor_id,
            new_datetime,
            appointment.duration_minutes
        )
        
        if new_datetime not in available_slots:
            return {"success": False, "error": "New time slot is not available"}
        
        appointment.appointment_datetime = new_datetime
        appointment.reminder_sent = False  # Reset reminder flag
        self.db.commit()
        
        return {"success": True, "appointment": appointment}
    
    def get_all_doctors(self, active_only: bool = True) -> List[Doctor]:
        """Get all doctors."""
        query = self.db.query(Doctor)
        if active_only:
            query = query.filter(Doctor.is_active == True)
        return query.all()
