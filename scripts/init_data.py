"""Initialize database with sample data."""
import sys
sys.path.append('.')

from src.database import init_db, get_db_session
from src.database.models import Doctor

def initialize_sample_data():
    """Add sample doctors to the database."""
    print("Initializing database...")
    init_db()
    
    with get_db_session() as db:
        # Check if doctors already exist
        existing = db.query(Doctor).first()
        if existing:
            print("Sample data already exists. Skipping...")
            return
        
        # Add sample doctors
        doctors = [
            Doctor(
                name="Dr. Sarah Johnson",
                specialization="General Practice",
                email="sarah.johnson@clinic.com",
                is_active=True
            ),
            Doctor(
                name="Dr. Michael Chen",
                specialization="Cardiology",
                email="michael.chen@clinic.com",
                is_active=True
            ),
            Doctor(
                name="Dr. Emily Rodriguez",
                specialization="Pediatrics",
                email="emily.rodriguez@clinic.com",
                is_active=True
            ),
        ]
        
        for doctor in doctors:
            db.add(doctor)
        
        db.commit()
        print(f"Added {len(doctors)} sample doctors")
        
        # Display doctors
        print("\nAvailable Doctors:")
        for doc in doctors:
            print(f"  - ID: {doc.id}, Name: {doc.name}, Specialization: {doc.specialization}")

if __name__ == "__main__":
    initialize_sample_data()
    print("\nDatabase initialization complete!")