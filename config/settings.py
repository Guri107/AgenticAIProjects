"""
Application settings and configuration management.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
import pytz


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False
    )
    
    # Google AI Configuration
    google_api_key: str = Field(..., description="Google API Key for Gemini")
    google_project_id: str = Field(default="", description="Google Cloud Project ID")
    
    # Twilio Configuration
    twilio_account_sid: str = Field(..., description="Twilio Account SID")
    twilio_auth_token: str = Field(..., description="Twilio Auth Token")
    twilio_whatsapp_number: str = Field(..., description="Twilio WhatsApp Number")
    
    # Database Configuration
    database_url: str = Field(..., description="Database connection URL")
    database_echo: bool = Field(default=False, description="Enable SQLAlchemy echo")
    
    # Redis Configuration
    redis_url: str = Field(default="redis://localhost:6379/0", description="Redis URL")
    
    # Application Configuration
    secret_key: str = Field(..., description="Secret key for sessions")
    flask_env: str = Field(default="development", description="Flask environment")
    
    # Clinic Configuration
    clinic_name: str = Field(default="Local Health Clinic", description="Clinic name")
    clinic_timezone: str = Field(default="America/New_York", description="Clinic timezone")
    clinic_working_hours_start: str = Field(default="09:00", description="Working hours start")
    clinic_working_hours_end: str = Field(default="17:00", description="Working hours end")
    clinic_working_days: str = Field(
        default="Monday,Tuesday,Wednesday,Thursday,Friday",
        description="Comma-separated working days"
    )
    
    # Appointment Configuration
    appointment_duration_minutes: int = Field(default=30, description="Default appointment duration")
    booking_advance_days: int = Field(default=30, description="How many days in advance can book")
    booking_minimum_hours: int = Field(default=2, description="Minimum hours before appointment")
    
    # Notification Configuration
    send_reminders: bool = Field(default=True, description="Enable appointment reminders")
    reminder_hours_before: int = Field(default=24, description="Hours before appointment to send reminder")
    
    @property
    def timezone(self) -> pytz.timezone:
        """Get the clinic timezone object."""
        return pytz.timezone(self.clinic_timezone)
    
    @property
    def working_days_list(self) -> List[str]:
        """Get list of working days."""
        return [day.strip() for day in self.clinic_working_days.split(',')]


# Global settings instance
settings = Settings()
